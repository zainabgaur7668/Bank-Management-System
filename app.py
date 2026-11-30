
import streamlit as st
import bcrypt
from database import create_connection

st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="centered"
)

st.title("🏦 Bank Management System")
st.subheader("Admin Login")

username = st.text_input("Username")
password = st.text_input("Password", type="password")

if st.button("Login", use_container_width=True):

    conn = create_connection()

    if conn is None:
        st.error("Database Connection Failed!")
    else:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM admin_users WHERE username = %s",
            (username,)
        )

        result = cursor.fetchone()

        if result:
            saved_password = result[0]

            if saved_password.startswith("$2b$"):
                password_match = bcrypt.checkpw(
                    password.encode("utf-8"),
                    saved_password.encode("utf-8")
                )
            else:
                password_match = password == saved_password

            if password_match:
                st.session_state["logged_in"] = True
                st.success("Login Successful!")
            else:
                st.error("Invalid Username or Password!")
        else:
            st.error("Invalid Username or Password!")

        cursor.close()
        conn.close()


if st.session_state.get("logged_in"):

    st.sidebar.title("🏦 Bank Menu")

    menu = st.sidebar.radio(
        "Select Option",
        [
            "Dashboard",
            "Create Account",
            "Check Balance",
            "Deposit Money",
            "Withdraw Money",
            "Transfer Money",
            "Transaction History",
            "View All Accounts",
            "Update Customer Details",

        ]
    )

    st.title("🏦 " + menu)

    if menu == "Dashboard":

        conn = create_connection()

        if conn:
            cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM accounts")
        total_accounts = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(balance) FROM accounts")
        total_balance = cursor.fetchone()[0] or 0

        col1, col2 = st.columns(2)

        col1.metric("Total Accounts", total_accounts)
        col2.metric("Total Bank Balance", f"₹{total_balance:,.2f}")

        cursor.close()
        conn.close()
    
    elif menu == "Create Account":

        st.subheader("Create New Bank Account")

        name = st.text_input("Customer Name")
        account_number = st.text_input("Account Number")
        balance = st.number_input("Opening Balance", min_value=0.0)

        if st.button("Create Account"):

            conn = create_connection()
            cursor = conn.cursor()

            try:
                cursor.execute(
                    """
                    INSERT INTO accounts
                    (customer_name, account_number, balance)
                    VALUES (%s, %s, %s)
                    """,
                    (name, account_number, balance)
                )

                conn.commit()
                st.success("Account Created Successfully!")

            except Exception as e:
                conn.rollback()
                st.error(f"Error: {e}")

            finally:
                cursor.close()
                conn.close()


    elif menu == "Check Balance":

        st.subheader("Check Account Balance")

        account_number = st.text_input("Enter Account Number")

        if st.button("Check Balance"):

            conn = create_connection()

            if conn:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT customer_name, balance FROM accounts WHERE account_number = %s",
                    (account_number,)
                )

                result = cursor.fetchone()

                if result:
                    st.success(f"Customer: {result[0]}")
                    st.metric("Account Balance", f"₹{result[1]:,.2f}")
                else:
                    st.error("Account Not Found!")

                cursor.close()
                conn.close()


    
    elif menu == "Deposit Money":

        st.subheader("Deposit Money")

        account_number = st.text_input("Account Number")
        amount = st.number_input("Deposit Amount", min_value=0.0)

        if st.button("Deposit"):

            if amount <= 0:
                st.error("Enter a Valid Amount!")

            else:
                conn = create_connection()

                if conn:
                    cursor = conn.cursor()

                    try:
                        cursor.execute(
                            "UPDATE accounts SET balance = balance + %s WHERE account_number = %s",
                            (amount, account_number)
                        )

                        if cursor.rowcount == 0:
                            raise Exception("Account Not Found!")

                        cursor.execute(
                            "INSERT INTO transactions (account_number, transaction_type, amount) VALUES (%s, %s, %s)",
                            (account_number, "Deposit", amount)
                        )

                        conn.commit()
                        st.success("Money Deposited Successfully!")

                    except Exception as e:
                        conn.rollback()
                        st.error(str(e))

                    finally:
                        cursor.close()
                        conn.close()


    elif menu == "Withdraw Money":

        st.subheader("Withdraw Money")

        account_number = st.text_input("Account Number")
        amount = st.number_input("Withdrawal Amount", min_value=0.0)

        if st.button("Withdraw"):

            if amount <= 0:
                st.error("Enter a Valid Amount!")

            else:
                conn = create_connection()

                if conn:
                    cursor = conn.cursor()

                    cursor.execute(
                        "UPDATE accounts SET balance = balance - %s WHERE account_number = %s AND balance >= %s",
                        (amount, account_number, amount)
                    )

                    if cursor.rowcount > 0:
                        conn.commit()
                        st.success("Money Withdrawn Successfully!")
                    else:
                        conn.rollback()
                        st.error("Insufficient Balance or Account Not Found!")

                    cursor.close()
                    conn.close()


    elif menu == "Transfer Money":

        st.subheader("Transfer Money")

        sender = st.text_input("Sender Account Number")
        receiver = st.text_input("Receiver Account Number")
        amount = st.number_input("Transfer Amount", min_value=0.0)

        if st.button("Transfer"):

            if amount <= 0:
                st.error("Enter a Valid Amount!")

            elif sender == receiver:
                st.error("Cannot Transfer to Same Account!")

            else:
                conn = create_connection()

                if conn:
                    cursor = conn.cursor()

                    try:
                        cursor.execute(
                            "UPDATE accounts SET balance = balance - %s WHERE account_number = %s AND balance >= %s",
                            (amount, sender, amount)
                        )

                        if cursor.rowcount == 0:
                            raise Exception("Sender Account Not Found or Insufficient Balance!")

                        cursor.execute(
                            "UPDATE accounts SET balance = balance + %s WHERE account_number = %s",
                            (amount, receiver)
                        )

                        if cursor.rowcount == 0:
                            raise Exception("Receiver Account Not Found!")

                        conn.commit()
                        st.success("Money Transferred Successfully!")

                    except Exception as e:
                        conn.rollback()
                        st.error(str(e))

                    finally:
                        cursor.close()
                        conn.close()


    elif menu == "View All Accounts":

        st.subheader("All Bank Accounts")

        conn = create_connection()

        if conn:
            cursor = conn.cursor()

            cursor.execute(
                "SELECT * FROM accounts"
            )

            records = cursor.fetchall()

            if records:
                st.dataframe(
                    records,
                    use_container_width=True
                )
            else:
                st.info("No Accounts Found!")

            cursor.close()
            conn.close()


    elif menu == "Transaction History":

        st.subheader("Transaction History")

        account_number = st.text_input("Enter Account Number")

        if st.button("View Transactions"):

            conn = create_connection()

            if conn:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT * FROM transactions WHERE account_number = %s",
                    (account_number,)
                )

                records = cursor.fetchall()

                if records:
                    st.dataframe(
                        records,
                        use_container_width=True
                    )
                else:
                    st.info("No Transactions Found!")

                cursor.close()
                conn.close()


    elif menu == "Update Customer Details":

        st.subheader("Update Customer Details")

        account_number = st.text_input("Account Number")
        new_name = st.text_input("New Customer Name")

        if st.button("Update Details"):

            if not new_name.strip():
                st.error("Please Enter Customer Name!")

            else:
                conn = create_connection()

                if conn:
                    cursor = conn.cursor()

                    cursor.execute(
                        "UPDATE accounts SET customer_name = %s WHERE account_number = %s",
                        (new_name, account_number)
                    )

                    if cursor.rowcount > 0:
                        conn.commit()
                        st.success("Customer Details Updated!")
                    else:
                        conn.rollback()
                        st.error("Account Not Found!")

                    cursor.close()
                    conn.close()








    else:
        st.info(menu + " feature will be added next.")


    if st.sidebar.button("Logout"):
        st.session_state["logged_in"] = False
        st.rerun()

