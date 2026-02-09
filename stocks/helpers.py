import requests
import math
from werkzeug.exceptions import NotFound
from extensions import cache

@cache.memoize()
def lookup(symbol):
    """Looks up a stock's information and latest price using CS50 Finance API."""
    url = f"https://finance.cs50.io/quote?symbol={symbol}"
    try:
        response = requests.get(url)
        response.raise_for_status() 
        quote_data = response.json()
        return {
            "name": quote_data["companyName"],
            "price": quote_data["latestPrice"],
            "symbol": symbol.upper()
        }
    except requests.RequestException as e:
        print(f"Request error: {e}")
    except (KeyError, ValueError) as e:
        print(f"Data parsing error: {e}")

    return None

def usd(value):
    """Formats a numeric value as USD."""
    return f"${value:,.2f}"

def error_for_login_input(username, password):
    """Validates login input."""
    errors = []

    if not username:
        errors.append("Must provide username.")
    if not password:
        errors.append("Must provide password.")
    
    return errors

def error_for_register_input(username, password, password_again):
    """Validates registration input."""
    errors = []

    if not username:
        errors.append("Must provide username.")
    if not password:
        errors.append("Must provide password.")
    if not password_again:
        errors.append("Must confirm password.")

    return errors

def validate_and_convert_transaction_input(symbol, shares, memo):
    """Validates and converts inputs for a stock transaction. Returns the 
    shares number as an integer and a list of error messages if available."""
    errors = []

    if not symbol:
        errors.append("Must provide valid stock symbol.")
    elif not lookup(symbol):
        errors.append("Stock not found.")
    
    if not shares:
        errors.append("Must provide number of shares.")
    else:
        try:
            shares = int(shares)
            if shares < 1:
                errors.append("Shares must be a positive integer.")
        except ValueError:
                errors.append("Shares must be a positive integer.")
    
    if memo and len(memo) > 250:
        errors.append("Memo must not exceed 250 characters.")
    
    return shares, errors

def error_for_stock_sale(holding, shares):
    """Validates if the sale of a stock is valid based on holding data."""
    if not holding:
        return "Holding not found."
    elif shares > holding["shares"]:
        return "Shares for sale can't exceed shares owned."
    else:
        return None

def error_for_stock_purchase(total_cost, cash):
    """Validates if the stock purchase is valid based on available cash."""
    if total_cost > cash:
        return "Insufficient funds."
    else:
        return None

def get_pagination(page_param, total_items, page_size):
    """Computes current page and total pages for pagination based on item
    number and page size."""
    try:
        page = int(page_param)
    except ValueError:
        raise NotFound(description="Invalid page number")

    total_pages = math.ceil(total_items / page_size) if total_items else 1

    if page < 1 or page > total_pages:
        raise NotFound(description="Invalid page number")

    return page, total_pages
