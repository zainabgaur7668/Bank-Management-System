
def login(cursor):

    attempts = 0

    while attempts < 3:

        username = input("Enter Username: ")
        password = input("Enter Password: ")

        cursor.execute(
            "SELECT password FROM admin_users WHERE username = %s",
            (username,)
        )

        result = cursor.fetchone()

        if result and password == result[0]:

            print("Login Successful!")
            return True

        else:
            attempts += 1

            print("Invalid Username or Password!")
            print("Attempts Left:", 3 - attempts)

    print("Maximum Attempts Reached!")
    return False


def change_password(conn, cursor):

    username = input("Enter Username: ")
    old_password = input("Enter Old Password: ")

    cursor.execute(
        "SELECT password FROM admin_users WHERE username = %s",
        (username,)
    )

    result = cursor.fetchone()

    if not result or old_password != result[0]:
        print("Incorrect Username or Old Password!")
        return

    new_password = input("Enter New Password: ")

    if not new_password.strip():
        print("Password Cannot Be Empty!")
        return

    cursor.execute(
        "UPDATE admin_users SET password = %s WHERE username = %s",
        (new_password, username)
    )

    conn.commit()

    print("Password Changed Successfully!")
