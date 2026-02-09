import os
import psycopg2
from psycopg2.extras import DictCursor
from contextlib import contextmanager

class DatabasePersistence:
    def __init__(self):
        self._setup_schema()
    
    @contextmanager
    def _database_connect(self):
        if os.environ.get("FLASK_ENV") == "production":
            connection = psycopg2.connect(os.environ["DATABASE_URL"])
        else:
            connection = psycopg2.connect(dbname="stocks")

        try:
            with connection:
                yield connection
        finally:
            connection.close()
    
    def _setup_schema(self):
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                               SELECT COUNT(*) FROM information_schema.tables
                               WHERE table_schema = 'public'
                               AND table_name = 'users'
                               """)
                if cursor.fetchone()[0] == 0:
                    cursor.execute("""
                                    CREATE TABLE users (
                                   id serial PRIMARY KEY, 
                                   username text UNIQUE 
                                                 NOT NULL, 
                                   hash text NOT NULL, 
                                   cash numeric(7, 2) NOT NULL 
                                                      DEFAULT 10000.00
                                   )""")
                cursor.execute("""
                               SELECT COUNT(*) FROM information_schema.tables
                               WHERE table_schema = 'public'
                               AND table_name = 'holdings'
                               """)
                if cursor.fetchone()[0] == 0:
                    cursor.execute("""
                                    CREATE TABLE holdings (
                                   id serial PRIMARY KEY, 
                                   user_id integer NOT NULL 
                                                   REFERENCES users(id)
                                                   ON DELETE CASCADE, 
                                   symbol text NOT NULL, 
                                   shares integer NOT NULL 
                                                  CHECK (shares > 0),
                                   average_cost numeric(6, 2) NOT NULL,
                                   CONSTRAINT unique_user_symbol 
                                                UNIQUE (user_id, symbol))
                                   """)
                cursor.execute("""
                               SELECT COUNT(*) FROM information_schema.tables
                               WHERE table_schema = 'public'
                               AND table_name = 'transactions'
                               """)
                if cursor.fetchone()[0] == 0:
                    cursor.execute("""
                                   CREATE TABLE transactions (
                                   id serial PRIMARY KEY,
                                   holding_id integer NOT NULL 
                                                    REFERENCES holdings(id)
                                                    ON DELETE CASCADE, 
                                   symbol text NOT NULL, 
                                   price numeric(6, 2) NOT NULL, 
                                   shares integer NOT NULL,
                                   transact_type varchar(4) NOT NULL 
                                    CHECK (transact_type IN ('Buy', 'Sell')),
                                   transacted timestamp NOT NULL 
                                                     DEFAULT CURRENT_TIMESTAMP,
                                   memo text) 
                                   """)
    
    def find_user_by_id(self, user_id):
        query = "SELECT * FROM users WHERE id = %s"
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (user_id,))
                return cursor.fetchone()
    
    def find_user_by_username(self, username):
        query = "SELECT * FROM users WHERE username = %s"
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (username,))
                return cursor.fetchone()
    
    def create_user(self, username, password_hash):
        query = """INSERT INTO users (username, hash) 
                VALUES (%s, %s) RETURNING id"""
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (username, password_hash))
                user_id = cursor.fetchone()["id"]
                return user_id
    
    def find_holdings_for_user(self, user_id):
        query = """SELECT * FROM holdings 
                WHERE user_id = %s 
                ORDER BY symbol ASC"""

        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (user_id,))
                result = [dict(row) for row in cursor.fetchall()]
                return result

    def find_holding(self, user_id, symbol):
        query = "SELECT * FROM holdings WHERE user_id = %s AND symbol = %s"
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (user_id, symbol))
                return cursor.fetchone()
    
    def find_holding_by_id(self, holding_id):
        query = "SELECT * FROM holdings WHERE id = %s"
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (holding_id,))
                return cursor.fetchone()

    def create_holding(self, user_id, symbol, shares, price):
        query = """INSERT INTO holdings (user_id, symbol, shares, average_cost) 
                VALUES (%s, %s, %s, %s) RETURNING id"""
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (user_id, symbol, shares, price))
                holding_id = cursor.fetchone()["id"]
                return holding_id

    def update_holding(self, user_id, symbol, shares, added_cost=None):
        if added_cost:
            query = """UPDATE holdings SET shares = shares + %s,
                    average_cost = (shares * average_cost + %s) / (shares + %s)
                    WHERE user_id = %s AND symbol = %s"""
            params = (shares, added_cost, shares, user_id, symbol)
        else:
            query = """UPDATE holdings SET shares = shares - %s
                    WHERE user_id = %s AND symbol = %s"""
            params = (shares, user_id, symbol)           
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)

    def delete_holding(self, user_id, symbol):
        query = "DELETE FROM holdings WHERE user_id = %s AND symbol = %s"
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (user_id, symbol))

    def create_transaction(
            self, holding_id, symbol, price, shares, transact_type, memo):
        query = """INSERT INTO transactions 
                (holding_id, symbol, price, shares, transact_type, memo)
                VALUES (%s, %s, %s, %s, %s, %s)"""
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (
                    holding_id, symbol, price, shares, transact_type, memo))

    def find_transactions_for_user_paginated(self, user_id, page, page_size):
        offset = (page - 1) * page_size
        query = """SELECT t.* FROM transactions t
                JOIN holdings h ON t.holding_id = h.id
                WHERE h.user_id = %s 
                ORDER BY t.transacted DESC
                LIMIT %s OFFSET %s"""
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (user_id, page_size, offset))
                return cursor.fetchall()
    
    def count_transactions_for_user(self, user_id):
        query = """SELECT COUNT(*) FROM transactions t
                JOIN holdings h ON t.holding_id = h.id
                WHERE h.user_id = %s"""
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (user_id,))
                return cursor.fetchone()[0]

    def find_holding_transactions_paginated(
                                self, holding_id, page, page_size):
        offset = (page - 1) * page_size
        query = """SELECT * FROM transactions 
                WHERE holding_id = %s 
                ORDER BY transacted DESC
                LIMIT %s OFFSET %s"""
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (holding_id, page_size, offset))
                return cursor.fetchall()

    def count_holding_transactions(self, holding_id):
        query = """SELECT COUNT(*) FROM transactions t
                JOIN holdings h ON t.holding_id = h.id
                WHERE h.id = %s"""
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (holding_id,))
                return cursor.fetchone()[0]

    def find_transaction_by_id(self, transaction_id):
        query = "SELECT * FROM transactions WHERE id = %s"
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (transaction_id,))
                return cursor.fetchone()

    def delete_transaction(self, holding_id, transaction_id):
        query = "DELETE FROM transactions WHERE holding_id = %s AND id = %s"
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (holding_id, transaction_id,))

    def update_transaction_memo(self, holding_id, transaction_id, new_memo):
        query = """UPDATE transactions SET memo = %s
                WHERE holding_id = %s AND id = %s"""
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (new_memo, holding_id, transaction_id))

    def get_cash_for_user(self, user_id):
        query = "SELECT cash FROM users WHERE id = %s"
        with self._database_connect() as conn:
            with conn.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(query, (user_id,))
                return cursor.fetchone()["cash"]

    def update_cash(self, user_id, amount):
        query = "UPDATE users SET cash = cash + %s WHERE id = %s"
        with self._database_connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (amount, user_id))