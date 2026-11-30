
import bcrypt


def login(conn, cursor):

    attempts = 0

    while attempts < 3:

        username = input("Enter Username: ")
        password = input("Enter Password: ")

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
                    hashed_password = bcrypt.hashpw(
                        password.encode("utf-8"),
                        bcrypt.gensalt()
                    ).decode("utf-8")

                    cursor.execute(
                        "UPDATE admin_users SET password = %s WHERE username = %s",
                        (hashed_password, username)
                    )
                    conn.commit()

            if password_match:
                print("Login Successful!")
                return True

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

    if not result:
        print("User Not Found!")
        return

    saved_password = result[0]

    if saved_password.startswith("$2b$"):
        password_match = bcrypt.checkpw(
            old_password.encode("utf-8"),
            saved_password.encode("utf-8")
        )
    else:
        password_match = old_password == saved_password

    if not password_match:
        print("Incorrect Old Password!")
        return

    new_password = input("Enter New Password: ")

    if not new_password.strip():
        print("Password Cannot Be Empty!")
        return

    hashed_password = bcrypt.hashpw(
        new_password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    cursor.execute(
        "UPDATE admin_users SET password = %s WHERE username = %s",
        (hashed_password, username)
    )

    conn.commit()

    print("Password Changed Successfully!")
