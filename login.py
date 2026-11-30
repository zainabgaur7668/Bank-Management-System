def login():

    attempts = 0

    while attempts < 3:

        username = input("Enter Username: ")
        password = input("Enter Password: ")

        if username == "admin" and password == "1234":

            print("Login Successful!")
            return True

        else:

            attempts += 1

            print("Invalid Username or Password!")
            print("Attempts Left:", 3 - attempts)

    print("Maximum Attempts Reached!")
    return False