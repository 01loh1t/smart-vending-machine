import socket # This module is used to create network communications
              # It also enables client-server communication using TCP/IP
import sqlite3 # Used for database operations using SQLite
import os # To check if database file exists
def initialise_database():
    db_exists = os.path.exists("shopping_system.db") # Checks if shopping_system.db exists
    conn = sqlite3.connect("shopping_system.db") # Connects to database
    cursor = conn.cursor() # Cursor to execute SQL statements

    if not db_exists:
        # If shopping_system.db does not exist, the SQL schema from shop.sql is executed
        with open("shop.sql", "r") as sql_file:
            sql_script = sql_file.read()
        cursor.executescript(sql_script)   
    else:
        print("Database already exists, skipping initialisation")

    conn.commit() # saves changes to database file
    conn.close() # closes the connection

initialise_database()

class Server:

    def __init__(self):
        # Network is being configured
        self.HOST = "localhost"
        self.PORT = 5000
        self.ADDRESS = (self.HOST, self.PORT)
        # Maximum number of bytes that can be received/sent
        self.BUFFSIZE = 1024

    def start_server(self):
        conn = sqlite3.connect("shopping_system.db")
        cursor = conn.cursor()
        '''A TCP socket is created(using IPV4 addressing).
        Socket binds, listens and handles client requests.'''
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(self.ADDRESS)
        s.listen(5)
        print("Server started")
        
        while True:
            
            print("\nWaiting for connection....")
            (client, address) = s.accept()
            print(f"Connection from {address} established.")

            # Receives an operation from the client
            client_query = client.recv(self.BUFFSIZE).decode()

            print(client_query)


            if client_query == "VIEW":
                
                # Retrieves all products
                cursor.execute("SELECT * FROM Products")

                # Retrieves the rows from the executed query
                products = cursor.fetchall() 

                # Formats details and send them to client
                # strings are joined with newline characters, creating one large multi-line string
                response = "\n".join(f"{row[0]}|{row[1]}|{row[2]}|{row[3]}" for row in products
                    )
                client.send(response.encode())
                print("Sending products to client")
                print()
                 
            elif client_query == "ADD":
                
                # Receives id and quantity from client
                id = client.recv(self.BUFFSIZE).decode()
                quantity = client.recv(self.BUFFSIZE).decode()
                print("Product ID:", id)
                print("Quantity:", quantity)

                # Gets product price
                cursor.execute("SELECT price FROM Products WHERE productID = ?", (id,))
                result = cursor.fetchone()

                if result is None: # This indicates no such product exists (invalid productID)
                    client.send("Invalid Product ID".encode())
                else:
                    quantity = int(quantity)
                    totalprice = quantity * result[0] # calculates total cost
            
                    cursor.execute("SELECT stock, productName FROM Products WHERE productID = ?", (id,))
                    product = cursor.fetchone()

                    # if product exists and there is enough stock, it is added to cart and stock is updated
                    if product and product[0] >= quantity: 
                        cursor.execute("INSERT INTO CartTransactions (productID, quantity, totalPrice) VALUES (?, ?, ?)",(id, quantity, totalprice))
                        cursor.execute("UPDATE Products SET stock = stock - ? WHERE productID = ?", (quantity, id))
                        conn.commit()
                        client.send(f"Added {quantity} of {product[1]} to cart".encode())
                    else:
                        client.send("Insufficient stock".encode()) # Not enough stock

            elif client_query == "CART":
                # Gets cart details, format them and send them to client
                cursor.execute(""" 
                SELECT c.transactionID, p.productName, c.quantity, p.price, c.totalPrice
                FROM CartTransactions c
                JOIN Products p ON c.productID = p.productID    
                """)
                cart_items = cursor.fetchall()
                if not cart_items:
                    client.send("Cart is empty".encode())
                else:
                 response = "\n".join(
                     f"{row[0]}|{row[1]}|{row[2]}|{row[3]}|{row[4]}" for row in cart_items
                 )
                 client.send(response.encode())

            elif client_query =="CANCEL":
                
                # if the customer wants to cancel the transaction, product stocks are restored and cart is deleted
                cursor.execute("SELECT productID, quantity FROM CartTransactions")
                cart_items = cursor.fetchall()

                if cart_items:
                    for product_id, quantity in cart_items:
                        cursor.execute("UPDATE Products SET stock = stock + ? WHERE productID = ?", (quantity, product_id))
                    
                    cursor.execute("DELETE FROM CartTransactions")
                    conn.commit()
                    client.send("Transaction cancelled successfully".encode())
                else:
                    client.send("Cart is already empty".encode())

            elif client_query == "CHECKOUT":
                cursor.execute(""" 
                SELECT c.transactionID, p.productName, c.quantity, p.price, c.totalPrice
                FROM CartTransactions c
                JOIN Products p ON c.productID = p.productID    
                """)
                cart_items = cursor.fetchall()
                if not cart_items:
                    client.send("Cart is empty".encode())
                else:
                    # Cart is cleared after checkout and purchase summary is sent to client
                    cursor.execute("DELETE FROM CartTransactions")
                    conn.commit()
                    response = "\n".join(
                        f"{row[1]}|{row[2]}|{row[3]}|{row[4]}" for row in cart_items # row[0](transactionID) is omitted 
                    )
                    client.send(response.encode())
            else:
                print("Unknown Command. Closing the connection.")
                client.close()
                conn.close()
                break                        

# Server is started
server = Server()
server.start_server()
