from bank import (
    create_account,
    check_balance,
    deposit_money,
    withdraw_money,
    transfer_money,
    view_all_accounts,
    transaction_history,
    search_account,
    update_customer,
    admin_dashboard,
    export_transactions,
    monthly_bank_report,
    calculate_interest
)

from database import create_connection
from login import login, change_password


# Database Connection
conn = create_connection()

if conn is None:
    print("Program Cannot Start Without Database Connection!")
    exit()

cursor = conn.cursor()


# Login System
if not login(conn,cursor):
    print("Access Denied!")
    cursor.close()
    conn.close()
    exit()
# Main Menu
def main_menu():

    print("\n================================")
    print("     BANK MANAGEMENT SYSTEM")
    print("================================")

    print("1. Create Account")
    print("2. Check Balance")
    print("3. Deposit Money")
    print("4. Withdraw Money")
    print("5. Transfer Money")
    print("6. View All Accounts")
    print("7. Transaction History")
    print("8. Exit")
    print("9. Search Account")
    print("10. Update Customer Details")
    print("11. Change Password")
    print("12. Admin Dashboard")
    print("13. Export Transaction History to CSV")
    print("14. Monthly Bank Report")
    print("15. Calculate Account Interest")


# Get Valid Amount from User
def get_amount(prompt):

    try:
        amount = float(input(prompt))
        return amount

    except ValueError:
        print("Invalid Amount! Please Enter Numbers Only.")
        return None


# Main Program Loop
while True:

    main_menu()

    try:
        choice = int(input("\nEnter your choice: "))

    except ValueError:
        print("Invalid Input! Please Enter a Number.")
        continue

    # Create Account
    if choice == 1:

        name = input("Enter Customer Name: ")

        if not name.strip():
            print("Customer Name Cannot Be Empty!")
            continue

        account_number = input("Enter Account Number: ")

        if not account_number.strip():
            print("Account Number Cannot Be Empty!")
            continue

        balance = get_amount("Enter Opening Balance: ")

        if balance is not None:
            create_account(conn, cursor, name, account_number, balance)

    # Check Balance
    elif choice == 2:

        acc_no = input("Enter Account Number: ")
        check_balance(cursor, acc_no)

    # Deposit Money
    elif choice == 3:

        acc_no = input("Enter Account Number: ")
        amount = get_amount("Enter Deposit Amount: ")

        if amount is not None:
            deposit_money(conn, cursor, acc_no, amount)

    # Withdraw Money
    elif choice == 4:

        acc_no = input("Enter Account Number: ")
        amount = get_amount("Enter Withdrawal Amount: ")

        if amount is not None:
            withdraw_money(conn, cursor, acc_no, amount)

    # Transfer Money
    elif choice == 5:

        sender = input("Enter Sender Account Number: ")
        receiver = input("Enter Receiver Account Number: ")
        amount = get_amount("Enter Transfer Amount: ")

        if amount is not None:
            transfer_money(conn, cursor, sender, receiver, amount)

    # View All Accounts
    elif choice == 6:

        view_all_accounts(cursor)

    # Transaction History
    elif choice == 7:

        acc_no = input("Enter Account Number: ")
        transaction_history(cursor, acc_no)

    # Exit
    elif choice == 8:

        print("Thank you for using Bank Management System!")

        cursor.close()
        conn.close()

        break

    # Search Account
    elif choice == 9:

        acc_no = input("Enter Account Number to Search: ")
        search_account(cursor, acc_no)

    # Update Customer Details
    elif choice == 10:

        acc_no = input("Enter Account Number: ")
        new_name = input("Enter New Customer Name: ")

        update_customer(conn, cursor, acc_no, new_name)

    elif choice == 11:

        change_password(conn, cursor)

    elif choice == 12:

        admin_dashboard(cursor)

    elif choice == 13:

        export_transactions(cursor)

    elif choice == 14:
        monthly_bank_report(cursor)


    elif choice == 15:
        calculate_interest(cursor)
    else:

        print("Invalid Choice! Please select 1 to 12.")

    