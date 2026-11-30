
from mysql.connector import IntegrityError

import csv


# Bank Account Class
class BankAccount:

    def __init__(self, name, account_number, balance):
        self.name = name
        self.account_number = account_number
        self.balance = balance

    def display_details(self):
        print("\n----- ACCOUNT CREATED SUCCESSFULLY -----")
        print("Customer Name:", self.name)
        print("Account Number:", self.account_number)
        print("Opening Balance:", self.balance)


# Create New Bank Account
def create_account(conn, cursor, name, account_number, balance):

    if not name.strip():
        print("Customer Name Cannot Be Empty!")
        return

    if not account_number.strip():
        print("Account Number Cannot Be Empty!")
        return

    if not account_number.isdigit():
        print("Account Number Must Contain Digits Only!")
        return

    if balance <= 0:
        print("Opening Balance Must Be Greater Than Zero!")
        return

    account = BankAccount(name, account_number, balance)

    sql = """
    INSERT INTO accounts (customer_name, account_number, balance)
    VALUES (%s, %s, %s)
    """

    values = (name, account_number, balance)

    try:
        cursor.execute(sql, values)
        conn.commit()

        print("\nAccount Created Successfully!")
        print("Account Saved in MySQL Database!")
        account.display_details()

    except IntegrityError:
        conn.rollback()
        print("Account Number Already Exists!")


# Check Account Balance
def check_balance(cursor, account_number):

    sql = """
    SELECT customer_name, account_number, balance
    FROM accounts
    WHERE account_number = %s
    """

    cursor.execute(sql, (account_number,))
    result = cursor.fetchone()

    if result:
        print("\n----- ACCOUNT DETAILS -----")
        print("Customer Name:", result[0])
        print("Account Number:", result[1])
        print("Available Balance:", result[2])
    else:
        print("Account Not Found!")


# Deposit Money
def deposit_money(conn, cursor, account_number, amount):

    if amount <= 0:
        print("Please Enter a Valid Amount!")
        return

    try:
        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = %s",
            (account_number,)
        )

        result = cursor.fetchone()

        if not result:
            print("Account Not Found!")
            return

        cursor.execute(
            """
            UPDATE accounts
            SET balance = balance + %s
            WHERE account_number = %s
            """,
            (amount, account_number)
        )

        cursor.execute(
            """
            INSERT INTO transactions
            (account_number, transaction_type, amount)
            VALUES (%s, %s, %s)
            """,
            (account_number, "Deposit", amount)
        )

        conn.commit()

        print("\nMoney Deposited Successfully!")

        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = %s",
            (account_number,)
        )

        new_balance = cursor.fetchone()[0]
        print("New Balance:", new_balance)

    except Exception as e:
        conn.rollback()
        print("Deposit Failed:", e)


# Withdraw Money
def withdraw_money(conn, cursor, account_number, amount):

    if amount <= 0:
        print("Please Enter a Valid Amount!")
        return

    try:
        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = %s",
            (account_number,)
        )

        result = cursor.fetchone()

        if not result:
            print("Account Not Found!")
            return

        balance = float(result[0])

        if amount > balance:
            print("Insufficient Balance!")
            return

        cursor.execute(
            """
            UPDATE accounts
            SET balance = balance - %s
            WHERE account_number = %s
            """,
            (amount, account_number)
        )

        cursor.execute(
            """
            INSERT INTO transactions
            (account_number, transaction_type, amount)
            VALUES (%s, %s, %s)
            """,
            (account_number, "Withdrawal", amount)
        )

        conn.commit()

        print("\nMoney Withdrawn Successfully!")

        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = %s",
            (account_number,)
        )

        new_balance = cursor.fetchone()[0]
        print("Remaining Balance:", new_balance)

    except Exception as e:
        conn.rollback()
        print("Withdrawal Failed:", e)


# Transfer Money
def transfer_money(conn, cursor, sender, receiver, amount):

    if sender == receiver:
        print("Cannot Transfer to Same Account!")
        return

    if amount <= 0:
        print("Enter a Valid Amount!")
        return

    try:
        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = %s",
            (sender,)
        )
        sender_result = cursor.fetchone()

        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = %s",
            (receiver,)
        )
        receiver_result = cursor.fetchone()

        if not sender_result:
            print("Sender Account Not Found!")
            return

        if not receiver_result:
            print("Receiver Account Not Found!")
            return

        sender_balance = float(sender_result[0])

        if amount > sender_balance:
            print("Insufficient Balance!")
            return

        cursor.execute(
            """
            UPDATE accounts
            SET balance = balance - %s
            WHERE account_number = %s
            """,
            (amount, sender)
        )

        cursor.execute(
            """
            UPDATE accounts
            SET balance = balance + %s
            WHERE account_number = %s
            """,
            (amount, receiver)
        )

        cursor.execute(
            """
            INSERT INTO transactions
            (account_number, transaction_type, amount)
            VALUES (%s, %s, %s)
            """,
            (sender, "Transfer Sent", amount)
        )

        cursor.execute(
            """
            INSERT INTO transactions
            (account_number, transaction_type, amount)
            VALUES (%s, %s, %s)
            """,
            (receiver, "Transfer Received", amount)
        )

        conn.commit()
        print("\nMoney Transferred Successfully!")

    except Exception as e:
        conn.rollback()
        print("Transfer Failed:", e)


# View All Bank Accounts
def view_all_accounts(cursor):

    cursor.execute(
        "SELECT customer_name, account_number, balance FROM accounts"
    )

    results = cursor.fetchall()

    if results:
        print("\n========== ALL BANK ACCOUNTS ==========")

        for account in results:
            print("--------------------------------")
            print("Customer Name:", account[0])
            print("Account Number:", account[1])
            print("Balance:", account[2])

        print("--------------------------------")

    else:
        print("No Accounts Found!")


# View Transaction History
def transaction_history(cursor, account_number):

    cursor.execute(
        """
        SELECT transaction_date, transaction_type, amount
        FROM transactions
        WHERE account_number = %s
        ORDER BY transaction_date DESC
        """,
        (account_number,)
    )

    results = cursor.fetchall()

    if results:
        print("\n========== TRANSACTION HISTORY ==========")

        for transaction in results:
            print("--------------------------------")
            print("Date:", transaction[0])
            print("Transaction Type:", transaction[1])
            print("Amount:", transaction[2])

        print("--------------------------------")

    else:
        print("No Transactions Found!")


# Search Account
def search_account(cursor, account_number):

    query = """
    SELECT customer_name, account_number, balance
    FROM accounts
    WHERE account_number = %s
    """

    cursor.execute(query, (account_number,))
    account = cursor.fetchone()

    if account:
        print("\n----- ACCOUNT FOUND -----")
        print("Customer Name:", account[0])
        print("Account Number:", account[1])
        print("Balance:", account[2])

    else:
        print("Account Not Found!")


# Update Customer Details
def update_customer(conn, cursor, account_number, new_name):

    if not new_name.strip():
        print("Customer Name Cannot Be Empty!")
        return

    cursor.execute(
        """
        UPDATE accounts
        SET customer_name = %s
        WHERE account_number = %s
        """,
        (new_name, account_number)
    )

    if cursor.rowcount > 0:
        conn.commit()
        print("Customer Details Updated Successfully!")
        print("New Customer Name:", new_name)

    else:
        print("Account Not Found!")

def admin_dashboard(cursor):

    # Total Accounts
    cursor.execute("SELECT COUNT(*) FROM accounts")
    total_accounts = cursor.fetchone()[0]

    # Total Bank Balance
    cursor.execute("SELECT SUM(balance) FROM accounts")
    total_balance = cursor.fetchone()[0] or 0

    # Total Transactions
    cursor.execute("SELECT COUNT(*) FROM transactions")
    total_transactions = cursor.fetchone()[0]

    # Total Deposits
    cursor.execute("""
        SELECT SUM(amount) FROM transactions
        WHERE transaction_type = 'Deposit'
    """)
    total_deposits = cursor.fetchone()[0] or 0

    # Total Withdrawals
    cursor.execute("""
        SELECT SUM(amount) FROM transactions
        WHERE transaction_type = 'Withdrawal'
    """)
    total_withdrawals = cursor.fetchone()[0] or 0

    # Display Dashboard
    print("\n========== ADMIN DASHBOARD ==========")
    print("Total Accounts:", total_accounts)
    print("Total Bank Balance: ₹", total_balance)
    print("Total Transactions:", total_transactions)
    print("Total Deposits: ₹", total_deposits)
    print("Total Withdrawals: ₹", total_withdrawals)
    print("=====================================")


# Export Transaction History to CSV
def export_transactions(cursor):

    cursor.execute("""
        SELECT transaction_date, account_number,
               transaction_type, amount
        FROM transactions
        ORDER BY transaction_date DESC
    """)

    transactions = cursor.fetchall()

    if not transactions:
        print("No Transactions Found!")
        return

    with open("transaction_history.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Date",
            "Account Number",
            "Transaction Type",
            "Amount"
        ])

        writer.writerows(transactions)

    print("Transaction History Exported Successfully!")
    print("File Name: transaction_history.csv")


    # Monthly Bank Report
def monthly_bank_report(cursor):

    cursor.execute("""
        SELECT 
            DATE_FORMAT(transaction_date, '%Y-%m') AS month,
            transaction_type,
            SUM(amount)
        FROM transactions
        GROUP BY month, transaction_type
        ORDER BY month DESC
    """)

    results = cursor.fetchall()

    print("\n======= MONTHLY BANK REPORT =======")

    if not results:
        print("No Transactions Found!")
        return

    for row in results:
        print("--------------------------------")
        print("Month:", row[0])
        print("Transaction Type:", row[1])
        print("Total Amount: ₹", row[2])

    print("===================================")


    # Savings Account Interest Calculator
def calculate_interest(cursor):

    account_number = input("Enter Account Number: ")

    cursor.execute(
        "SELECT balance FROM accounts WHERE account_number = %s",
        (account_number,)
    )

    result = cursor.fetchone()

    if not result:
        print("Account Not Found!")
        return

    balance = float(result[0])

    interest_rate = 4  # Annual interest rate: 4%

    interest = (balance * interest_rate) / 100

    print("\n======= INTEREST DETAILS =======")
    print("Account Number:", account_number)
    print("Current Balance: ₹", balance)
    print("Annual Interest Rate:", interest_rate, "%")
    print("Annual Interest: ₹", round(interest, 2))
    print("================================")