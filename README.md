# My Stocks - A Stock Portfolio

![My Stocks App](<Screenshot 2025-02-17 at 10.14.15 PM.png>)


- [My Stocks - A Stock Portfolio](#my-stocks---a-stock-portfolio)
  - [Overview](#overview)
  - [How to Run](#how-to-run)
    - [Technical Prerequisites](#technical-prerequisites)
    - [Steps to Install, Configure, and Run](#steps-to-install-configure-and-run)
    - [Views and Functionalities](#views-and-functionalities)
  - [Design Choices and Trade-offs](#design-choices-and-trade-offs)
  - [A Final Note and Credits](#a-final-note-and-credits)

## Overview
My Stocks is a web application that allows users to simulate the processes of quoting, trading, and managing their stock holdings. Users can register for a new account, log in, get stock quotes (fetched from CS50 Finance API), "buy" and "sell" shares with fake money, and view their portfolio. They can also review, update (only supported for the "memo" column), and delete their transaction records.

The application is built with Python, Flask (with Jinja2 as the templating engine), PostgresSQL (with psycopg2 as the database adapter), and Poetry that provides dependency management.

## How to Run
### Technical Prerequisites
Before installing and running the application, make sure you have the following installed:
- Python 3.12
- Google Chrome Version 132.0.6834.160 (Official Build) (arm64)
- PostgreSQL 16.4
- Poetry 1.8.3

### Steps to Install, Configure, and Run
1. Change the current working directory to the project's root directory
   - Open a terminal window, locate the unzipped project folder `stock_app`, and move into it using `cd` commands

2. Install dependencies
   - In the project's root directory, `stock_app`, run command `poetry install` to install the required packages

3. Create the required database
   - Run command `createdb stocks` to create a PostgreSQL database for the project

4. Set up the database schema (optional) 
   - **This step can be skipped if you want to work with a fresh database,** and `app.py` will automatically set up the database schema when it runs
   - Follow the following instructions **if you want to log in as a registered user and work with existing data:**
     - Run command `psql -d stocks < stocks.sql` to create the tables and insert existing data.
     - Use the following credential to log in:
       - Username: tumi
       - Password: 123

5. *Optional* configurations
   - Cache duration: cache is used for API-fetched stock quotes to mitigate the delay in refreshing the portfolio page. The default timeout is set to 15 seconds. You can configure this in `extensions.py` by editing the value of `'CACHE_DEFAULT_TIMEOUT'`, but note that shorter timeout means more frequent delay in loading the portfolio (index) page.
   - Number of items per page: pagination is provided for views with tables. The default is set to 10 items per page, and you can configure this in `config.py` by editing `PAGE_SIZE`.
  
6. When you are ready to run the app, run command `poetry run python app.py` and then type in the browser's address bar: `localhost:5003/`. You will be first directed to the login page, but feel free to click "Register" at the upper right corner to create a new account. New users will receive $10,000 cash in their accounts.

### Views and Functionalities
- **Register**: Allow a new user to register for an account, flashing one or more error messages if the user input is incomplete, if the two entries of the password do not match, or if the username already exists in the database.

- **Log In**: Allow an existing user to log in, flashing an error message if the user input is incomplete, or if the user credential is invalid. If a user tries to access any other pages before logging in, they will be redirected to the login page, and after they log in, they will be redirected to the previously requested view (URL).

- **Portfolio (Index Page)**: A paginated page that displays a table of the logged-in user's stock holdings, number of shares, average cost, "current (market)" price, total value of each holding, and options to buy and sell from the portfolio page. You can click on the "My Stocks" brand name to refresh the portfolio view (stock prices and account total will be updated).
    - **Transaction History for Individual Stock**: When clicking on the hyperlinked stock symbol on the portfolio page, the user will be redirected to a paginated view of the transaction history for that stock. In this view, the user can update the memo of any record or delete any record.

- **Quote**: Allow the logged-in user to look up "real" stock quotes (fetched by a free API) by typing in a valid stock symbol. The quote result page allows the user to buy shares of the quoted stock directly.

- **Buy**: Allow the logged-in user to "buy" shares of a stock by typing in a valid stock symbol, a number of shares, and an optional transaction memo, flashing a message if the purchase is successful or unsuccessful (i.e., due to invalid stock symbol, insufficient funds, or other input errors).

- **Sell**: Allow the logged-in user to sell shares of their currently owned stocks by selecting a stock symbol from the drop-down menu and typing in a number of shares and an optional memo, flashing a message if the sale is successful or unsuccessful (i.e., if requested holding doesn't exist, if requested shares exceeds shares owned, or if there are other input errors.)

- **History**: A paginated page that allows the logged-in user to review their transaction history. If the user sells all shares of a stock holding (hence effectively deleting the holding), its associated transaction records will be automatically deleted. The user also has the option to manually delete any record, and this won't affect the associated stock holding. Moreover, the user can edit their transaction memo retrospectively.

## Design Choices and Trade-offs
1. Database Schema Design
The application uses three database tables: `users`, `holdings`, and `transactions`. The `users` table stores the username, password, and cash amount for each user, and it has a one-to-many relationship to the `holdings` table, which is established by latter's attribute `user_id` that references the former's `id` attribute. Deleting a user will automatically deletes all holdings associated with that user.

`holdings` is one of the two primary tables in this project, and it stores the stock symbol, number of shares, average cost of each holding, and the id of the user that owns the holding. The other primary table is `transactions`, which stores the stock symbol, transaction price, number of shares, transaction type ("Buy" or "Sell"), and memo of each transaction. It also stores the `holding_id` that associates each transaction with a specific stock holding by referencing its `id`. In this app, when a holding is deleted (i.e., all shares are sold), its associated transaction records are automatically deleted.

In real-world stock apps, transaction records might be preserved for historical references even if the holding they reference no longer exists. However, to fulfill the requirements of this project and to prevent orphaned records, the `holdings` table is designed to have a one-to-many relationship to `transactions` with cascade delete, and when a holding is deleted, its associated transaction records are deleted automatically.

2. Use of API
**It's important to note that the CS50 Finance API used in this project does NOT reflect up-to-date stock prices,** but it does work as other similar APIs in that it reflects "real-time" changes in stock prices. I have tried another API that provides up-to-date prices, but the free version only allows 27 requests a day, which is far below the demand of this project. However, the selected API suffices to showcase the functionalities of the app.

When the user logs in, the portfolio (index) page would take several seconds to display as the API is being called for the first time. Also, since the API doesn't support batch request, a separate call will be made for each stock in the portfolio, one after another. Each request (refresh) of the portfolio view also calculates the current total value of each holding and the account total value based on the latest prices. Subsequent requests of the view within the cache duration (default is 15 seconds) will be fast. Other views in the app refresh normally.

## A Final Note and Credits
This project was developed upon a toy project I made for Harvard CS50 course as I practiced building web apps with Flask. The project started with the idea of the course assignment and extended beyond it, using a different tech stack and providing more features. The database schema design and all Python and HTML/CSS codes in this project are my work, except for the `lookup` (API request) and `usd` (Jinja filter) functions in `helpers.py`, which were directly taken from the assignment starter code ©2025 David J. Malan/Harvard CS50.
