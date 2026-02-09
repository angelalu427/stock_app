import os
import secrets
import bcrypt
from functools import wraps
from flask import (
    Flask,
    g,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
    )
from extensions import cache
from werkzeug.exceptions import NotFound
from decimal import Decimal
from stocks.helpers import (
    lookup,
    usd,
    validate_and_convert_transaction_input,
    error_for_register_input,
    error_for_login_input,
    error_for_stock_purchase,
    error_for_stock_sale,
    get_pagination,
    )
from config import PAGE_SIZE
from stocks.database_persistence import DatabasePersistence

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

app.jinja_env.filters["usd"] = usd

app.config['CACHE_TYPE'] = 'simple'
app.config['CACHE_DEFAULT_TIMEOUT'] = 15

cache.init_app(app)

def login_required(f):
    """Decorator: checks if the user is logged in."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # If user is not logged in, stores the requested URL in session and
        # redirects to login
        if session.get("user_id") is None:
            session['next'] = request.url
            flash("Please log in.")
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated_function

def require_holding(f):
    """Decorator: ensures the specified holding exists for the logged in user. 
    If found, passes it to the view. If not, raises a NotFound error."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session["user_id"]
        symbol = kwargs.get("symbol")
        holding = g.storage.find_holding(user_id, symbol)
        if not holding or holding['user_id'] != session["user_id"]:
            raise NotFound(description="Holding not found")
        return f(holding=holding, *args, **kwargs)

    return decorated_function

def require_transaction(f):
    """Decorator: ensures the specified transaction and its associated holding 
    exist and belong to the logged in user. If found, passes both to the view.
    If not, raises a NotFound error."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        transaction_id = kwargs.get('transaction_id')
        transaction = g.storage.find_transaction_by_id(transaction_id)
        if not transaction:
            raise NotFound(description="Transaction not found")
        holding = g.storage.find_holding_by_id(transaction["holding_id"])
        if not holding or holding["user_id"] != session["user_id"]:
            raise NotFound(description="Transaction not found")
        return f(holding=holding, transaction=transaction, *args, **kwargs)

    return decorated_function

@app.before_request
def load_db():
    """Loads the database persistence object into g before each request."""
    g.storage = DatabasePersistence()

@app.errorhandler(404)
def page_not_found(e):
    # Render a 404 template that includes navigational links.
    return render_template('404.html', error=e), 404

@app.route("/")
def index():
    """Redirects to login if user is not logged in, else to portfolio."""
    if session.get("user_id") is None:
        return redirect(url_for("login"))
    return redirect(url_for('show_portfolio'))

@app.route("/register", methods=["GET", "POST"])
def register():
    """Handles new user registration."""
    # For POST requests, validates registration input
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")
        password_again = request.form.get("password_again")

        errors = error_for_register_input(username, password, password_again)
        
        user = g.storage.find_user_by_username(username)
        if user:
            errors.append("Username already exists.")
        if password != password_again:
            errors.append("Passwords do not match.")
        
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("register.html", username=username)
    
        # Hashes the password
        hashed_pwd_bytes = bcrypt.hashpw(
                                password.encode('utf-8'), bcrypt.gensalt())
        hashed_pwd_str = hashed_pwd_bytes.decode('utf-8')

        # Creates a new user and stores their login credentials in database
        user_id = g.storage.create_user(username, hashed_pwd_str)
        # Logs the user in and redirects to the portfolio page
        session["user_id"] = user_id
        flash("You are registered!", "success")
        return redirect(url_for('show_portfolio'))

    # For GET requests, renders the registration page
    return render_template("register.html")

def validate_and_retrieve_user(username, password):
    """Validates user's credentials by comparing the provided password with 
    the stored hash. If valid, returns the user object; otherwise, None."""
    user = g.storage.find_user_by_username(username)
    if user and bcrypt.checkpw(
                    password.encode('utf-8'), user["hash"].encode('utf-8')):
        return user

@app.route("/login", methods=["GET", "POST"])
def login():
    """Handles user login."""
    session.pop("user_id", None)

    # For POST requests, validates login input
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password")
        errors = error_for_login_input(username, password)

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("login.html")

        # Checks user's credentials, if valid, logs user in
        user = validate_and_retrieve_user(username, password)
        if user:
            session["user_id"] = user["id"]
            flash(f"Welcome {username}!", "success")

            # Redirects user to the originally requested URL if available, 
            # otherwise, to the portfolio view
            next_page = session.pop("next", None)
            if next_page:
                return redirect(next_page)
            else:
                return redirect(url_for('show_portfolio'))
        else:
            flash("Invalid username and/or password.", "error")
            return render_template("login.html")
        
    # For user reaching the route via GET requests, renders the login page
    return render_template("login.html")

@app.route("/logout")
def logout():
    """Logs the current user out."""
    session.pop('user_id', None)
    flash("You are logged out.", "success")

    return redirect(url_for("login"))

@app.route("/portfolio")
@login_required
def show_portfolio():
    """Displays the stock portfolio for the logged in user with pagination."""
    # Retrieves user's cash and holdings
    cash = g.storage.get_cash_for_user(session["user_id"])
    account_total_value = cash
    holdings = g.storage.find_holdings_for_user(session["user_id"])
    # Creates an empty list to store updated holding information
    updated_holdings = []

    # If holdings found, updates the retrieved holding objects with the latest
    # price, calculates updated holding value and total account value, and 
    # stores results to a list of updated holdings
    if holdings:
        for holding in holdings:
            stock = lookup(holding["symbol"])
            if stock:
                holding["name"] = stock["name"]
                holding["price"] = Decimal(str(stock["price"]))
                holding["total_value"] = holding["shares"] * holding["price"]
                account_total_value += holding["total_value"]
                updated_holdings.append(holding)

    # Handles pagination in the route to avoid querying the database 
    # separately for all rows and paginated rows
    holdings_count = len(updated_holdings)
    page, total_pages = get_pagination(
                request.args.get("page", "1"), holdings_count, PAGE_SIZE)
    start = (page - 1) * PAGE_SIZE
    end = start + PAGE_SIZE
    holdings_paginated = updated_holdings[start:end]
    
    # Renders the paginated portfolio view
    return render_template(
        "portfolio.html", 
        holdings=holdings_paginated, 
        holdings_count=holdings_count,
        cash=cash, 
        total=account_total_value,
        current_page=page,
        total_pages=total_pages
        )

@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Handles stock quote requests."""
    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip().upper()
        if symbol:
            stock = lookup(symbol)
            if stock:
                return render_template("quoted.html", stock=stock)
            else:
                flash("Stock not found.", "error")
        else:
            flash("Must enter a stock symbol.", "error")

    return render_template("quote.html")

@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Handles the buying of shares of a stock."""
    # Retrieves user's cash value from database
    cash = g.storage.get_cash_for_user(session["user_id"])

    # For POST requests, retrieves an validates transaction input
    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip().upper()
        shares = request.form.get("shares", "").strip()
        memo = request.form.get("memo", "").strip()
        shares, errors = validate_and_convert_transaction_input(
            symbol, shares, memo)

        # Retrieves stock's latest price and ensures requested purchase is 
        # valid based on available cash
        if not errors:
            stock = lookup(symbol)
            price = Decimal(str(stock["price"]))
            total_cost =  price * shares
            purchase_error = error_for_stock_purchase(total_cost, cash)
            if purchase_error:
                errors.append(purchase_error)

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template(
                'buy.html', symbol=symbol, shares=shares, memo=memo, cash=cash)

        # Updates or creates holding in database as necessary
        existing_holding = g.storage.find_holding(session["user_id"], symbol)
        if existing_holding:
            g.storage.update_holding(
                session["user_id"], symbol, shares, total_cost)
            holding_id = existing_holding["id"]
        else:
            holding_id = g.storage.create_holding(
                session["user_id"], symbol, shares, price)
        
        # Creates transaction record in database
        g.storage.create_transaction(
            holding_id, symbol, price, shares, "Buy", memo)
        # Updates user's cash value
        g.storage.update_cash(session["user_id"], -total_cost)
        flash(f"{shares} shares of {symbol} successfully bought!", "success")
        return redirect(url_for('show_portfolio'))
    # For GET requests
    else:
        # Renders the buy view and prefills symbol if available (i.e., buying 
        # via the portfolio page) 
        prefilled_symbol = request.args.get("symbol", "")
        return render_template("buy.html", cash=cash, symbol=prefilled_symbol)

@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Handles selling of shares of a stock."""
    # Retrieves user's holdings from database
    holdings = g.storage.find_holdings_for_user(session["user_id"])

    # For POST requests, retrieves and validates transaction input
    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip().upper()
        shares = request.form.get("shares", "").strip()
        memo = request.form.get("memo", "").strip()
        shares, errors = validate_and_convert_transaction_input(
            symbol, shares, memo)
        
        # Ensures requested holding exists and shares number is valid
        if not errors:
            holding = g.storage.find_holding(session["user_id"], symbol)
            sale_error = error_for_stock_sale(holding, shares)
            if sale_error:
                errors.append(sale_error)
        
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template(
                'sell.html', 
                holdings=holdings, 
                symbol=symbol, 
                shares=shares, 
                memo=memo
                )

        # Retrieves stock's latest price, creates transaction, and updates cash
        stock = lookup(symbol)
        price = Decimal(str(stock["price"]))
        total_proceeds = price * shares
        g.storage.create_transaction(
            holding["id"], symbol, price, shares, "Sell", memo)
        g.storage.update_cash(session["user_id"], total_proceeds)
        
        # Deletes or updates holding from database based on remaining shares
        remaining_shares = holding["shares"] - shares
        if remaining_shares == 0:
            g.storage.delete_holding(session["user_id"], symbol)
        else:
            g.storage.update_holding(session["user_id"], symbol, shares)

        flash(f"{shares} shares of {symbol} successfully sold!", "success")
        return redirect(url_for('show_portfolio'))
    # For GET requests
    else:
        # Renders the sell view and prefills symbol if available (i.e., 
        # selling via the portfolio page)
        prefilled_symbol = request.args.get("symbol", "")
        return render_template(
            "sell.html", holdings=holdings, symbol=prefilled_symbol)

@app.route("/history/")
@login_required
def show_all_transactions():
    """
    Displays the transaction history for the logged in user with pagination.
    """ 
    total_transactions_count = g.storage.count_transactions_for_user(
                                                        session["user_id"])
    page, total_pages = get_pagination(
            request.args.get("page", "1"), total_transactions_count, PAGE_SIZE)

    transactions_paginated = g.storage.find_transactions_for_user_paginated(
                            session["user_id"], page, PAGE_SIZE)

    return render_template(
        "history.html", 
        total_transactions_count=total_transactions_count,
        transactions=transactions_paginated, 
        current_page=page, 
        total_pages=total_pages
        )

@app.route("/portfolio/<string:symbol>/history")
@login_required
@require_holding
def show_holding_transactions(holding, symbol):
    """
    Displays the transaction history for a specific holding with pagination.
    """
    holding_transactions_count = g.storage.count_holding_transactions(
                                                                holding["id"])
    page, total_pages = get_pagination(
        request.args.get("page", "1"), holding_transactions_count, PAGE_SIZE)
    
    holding_transactions_paginated = (
                                g.storage.find_holding_transactions_paginated(
                                                holding["id"], page, PAGE_SIZE)
                                    )                        

    return render_template(
        "holding_history.html",
        symbol=symbol,
        holding_transactions_count=holding_transactions_count,
        transactions=holding_transactions_paginated, 
        current_page=page,
        total_pages=total_pages)

@app.route("/history/<int:transaction_id>/update", methods=["POST"])
@login_required
@require_transaction
def update_transaction_memo(holding, transaction, transaction_id):
    """Updates the memo for a specified transaction."""
    new_memo = request.form.get("memo", "").strip()
    # Initializes the redirect URL to the URL from where the request was made,
    # if not available, falls back to the transaction history view
    next_url = request.form.get("next") or url_for("show_all_transactions")

    if len(new_memo) > 250:
        flash("Memo must not exceed 250 characters.", "error")
        return redirect(next_url)
    g.storage.update_transaction_memo(holding["id"], transaction_id, new_memo)
    flash("Transaction memo updated successfully!", "success")

    return redirect(next_url)

@app.route("/history/<int:transaction_id>/delete", methods=["POST"])
@login_required
@require_transaction
def delete_transaction(holding, transaction, transaction_id):
    """Deletes a specified transaction for the logged in user."""
    # Initializes the redirect URL to the URL from where the request was made,
    # if not available, falls back to the transaction history view
    next_url = request.form.get("next") or url_for("show_all_transactions")
    g.storage.delete_transaction(holding["id"], transaction_id)
    flash("Transaction deleted successfully.", "success")
    return redirect(next_url)

if __name__ == "__main__":
    if os.environ.get("FLASK_ENV") == "production":
        app.run(debug=False)
    else:
        app.run(debug=True, port=5003)