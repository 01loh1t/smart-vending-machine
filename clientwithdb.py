import socket
from time import sleep # Used to pause execution temporarily

from tkinter import *   # imports all classes and functions used for building GUI components
from tkinter import messagebox

from matplotlib.figure import Figure # Used to plot stock graph
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # Embeds Matplotlib graph in Tkinter
 
# Create a main GUI window
root = Tk()
root.title("Smart Vending Machine")
root.geometry("1330x800")
root.configure(bg="midnight blue")

# These two variables will be used when adding products to cart
productID = StringVar()
quantity = StringVar()

class Client:
    def __init__(self):
        # Network is being configured
        self.HOST = "localhost"
        self.PORT = 5000
        self.ADDRESS = (self.HOST, self.PORT)
        self.canvas = None

        # Maximum number of bytes that can be received/sent
        self.BUFFSIZE = 1024

    def connect_to_server(self, operation, product_box=None, frame=None):
        '''Opens a socket, operation is sent only when the button is pressed'''
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # View products and plot stock graph
        if operation == "VIEW":
            nameplot = []
            stockplot = []
            s.connect(self.ADDRESS)
            s.send(operation.encode())

            sleep(0.1)  # Pause to allow server to process previous request before the next recv

            recv_message = s.recv(self.BUFFSIZE).decode()

            # text box is cleared first
            # displays received product list in the text box that was passed as parameter (product_text)
            product_box.delete("1.0", END)
            product_box.insert(END, "Available Products:\n")
            product_box.insert(END, f"{"Product_ID":<14} | {"Product Name":<25} | ${"Price":<6} | ${"Stock"}\n")
            product_box.insert(END, "----------------------------------------------------------------\n")

            # splits the string into individual lines and takes one line
            for line in recv_message.split("\n"):
                if line.strip(): # skips empty lines
                    product_id, name, price, stock = line.split("|") # unpacks data in these variables
                    nameplot.append(name)
                    stockplot.append(int(stock))
                    product_box.insert(END,f"{product_id:<15}| {name:<25} | ${price:<7}| {stock}\n")

            # Removes any old graph
            if self.canvas:
                self.canvas.get_tk_widget().destroy()

            # Plots data using Matplotlib
            fig = Figure(figsize=(6, 3.5), dpi=100)
            ax = fig.add_subplot(111)
            ax.plot(nameplot, stockplot, c="blue", marker=".", alpha=1)
            ax.set_xticks(range(len(nameplot)))
            ax.set_xticklabels(nameplot, fontsize = 7)
            ax.set_xlabel("Products")
            ax.set_ylabel("Amount")
            ax.set_title("Product Stock", fontsize= 10)

            self.canvas = FigureCanvasTkAgg(fig, master= frame)
            self.canvas.draw()
            self.canvas.get_tk_widget().pack(pady= (0,5))

        # Add a selected product and quantity to cart
        elif operation == "ADD":

            sleep(0.05)
            errors = []
            product_id = productID.get().strip()
            number = quantity.get().strip()

            # Input validation
            if not product_id:
                errors.append("Product ID not entered.")

            if not number:
                errors.append("Quantity not entered.")
            else:
                try:
                    number_integer = int(number)
                    if number_integer<= 0:
                        errors.append("Quantity should be positive")
                except ValueError:
                    errors.append("Quantity should be a valid integer")

            if errors:
                messagebox.showerror("Input Error", "\n".join(errors))
                return

            else:
                # sends product ID and quantity to server
                s.connect(self.ADDRESS)
                s.send(operation.encode())
                sleep(0.1)
                s.send(product_id.encode()) 
                sleep(0.1)
                s.send(number.encode())

                #server response is displayed
                message = s.recv(self.BUFFSIZE)
                messagebox.showinfo("Message",message.decode())

        # View items in cart
        elif operation == "CART":

            s.connect(self.ADDRESS)
            s.send(operation.encode())

            recv_message = s.recv(self.BUFFSIZE).decode()

            if "Cart is empty" in recv_message:
                product_box.delete("1.0", END)
                messagebox.showinfo("Message",recv_message)
            else:
             
             product_box.delete("1.0", END)
             product_box.insert(END, "Your Cart:\n")
             product_box.insert(END, f"{"Transaction_ID":<15} | {"Product Name":<25} | {"Quantity":<8} | ${"Price":<7} | ${"Total"}\n")
             product_box.insert(END, "------------------------------------------------------------------------------\n")

             for line in recv_message.split("\n"):
                 if line.strip():
                     transaction_id, prod_name, prod_quantity, prod_price, total = line.split("|")
                     product_box.insert(END, f"{transaction_id:<15} | {prod_name:<25} | {prod_quantity:<8} | ${float(prod_price):<7.2f} | ${float(total):.2f}\n")

        # Cancel all cart items and restore stock
        elif operation == "CANCEL":
            
            s.connect(self.ADDRESS)
            s.send(operation.encode())

            recv_message = s.recv(self.BUFFSIZE).decode()
            messagebox.showinfo("Message",recv_message)

        # Finalise purchase and display transaction summary
        elif operation == "CHECKOUT":

            s.connect(self.ADDRESS)
            s.send(operation.encode())

            recv_message = s.recv(self.BUFFSIZE).decode()

            if "Cart is empty" in recv_message:
                messagebox.showinfo("Message",recv_message)
            else:

                product_box.insert(END, " \n")
                product_box.insert(END, "Checkout successful!\n")
                product_box.insert(END, "Transaction Summary:\n")

                overall_total = 0

                for line in recv_message.split("\n"):
                    if line.strip():
                        prod_name, prod_quantity, prod_price, total = line.split("|")
                        product_box.insert(END, f"{prod_name:<25} - Quantity: {prod_quantity:<8} - Total: ${float(total):.2f}\n")
                        overall_total += float(total)
                
                product_box.insert(END, f"Sub total: ${float(overall_total):.2f}\n")
        
        # Quits the GUI
        elif operation == "QUIT":
            root.quit()

        s.close() # Closing the socket after use

# A client object is created
client = Client()

# GUI layout and controls
def main():
    
    # Left frame : View product and Add to Cart
    # View product
    left_frame = LabelFrame(root, text="PRODUCTS", bg="midnight blue", fg="white", padx=10, pady=10, font=("Roboto Flex", 11, "bold"),
                             labelanchor="n")
    
    left_frame.grid(row=0, column=0, padx=10, pady=10)

    product_text = Text(left_frame, width=70, height=12)
    product_text.pack()

    view_products_button = Button(left_frame, text="View Products", font=("Roboto Flex", 9, "bold"),
                                   command=lambda: client.connect_to_server("VIEW",product_text, left_frame))
    view_products_button.pack(pady=(5)) #lambda helps to display things when button is pressed.

    # Add to Cart
    product_id_label = Label(left_frame, text="Product ID:", font=("Roboto Flex", 9, "italic", "bold"))
    product_id_label.pack()

    product_id_entry = Entry(left_frame, textvariable= productID)
    product_id_entry.pack(pady=(5, 5))

    quantity_label = Label(left_frame, text="Quantity:", font=("Roboto Flex", 9, "italic", "bold"))
    quantity_label.pack()

    quantity_entry = Entry(left_frame, textvariable= quantity)
    quantity_entry.pack(pady=(5, 5))

    add_to_cart_button = Button(left_frame, text="Add to Cart",font=("Roboto Flex", 9, "bold"), 
                                command= lambda:client.connect_to_server("ADD"))
    
    add_to_cart_button.pack(pady=5)
    
    # Right frame: Cart and transaction actions
    # View cart
    right_frame = LabelFrame(root, text="VIEW CART AND CHECKOUT", bg="midnight blue", fg="white", padx=10, pady=10, font=("Roboto Flex", 11, "bold"),
                               labelanchor="n")
    
    right_frame.grid(row=0, column=1, padx=10, pady=10)

    cart_text = Text(right_frame, width=80, height=20)
    cart_text.pack()

    view_cart_button = Button(right_frame, text="View Cart",font=("Roboto Flex", 9, "bold"),
                               command= lambda:client.connect_to_server("CART" ,cart_text))
    view_cart_button.pack(pady=5)

    # Cancel transaction
    cancel_button = Button(right_frame, text= "Cancel Transaction",font=("Roboto Flex", 9, "bold"),
                            command= lambda:client.connect_to_server("CANCEL" ,cart_text))
    cancel_button.pack(pady=5)

    # Checkout
    checkout_button = Button(right_frame, text= "Checkout",font=("Roboto Flex", 9, "bold"),
                              command= lambda:client.connect_to_server("CHECKOUT" ,cart_text))
    checkout_button.pack(pady=(5, 5))

    # Exits the window
    exit_button = Button(right_frame, text="Exit",font=("Roboto Flex", 9, "bold"),
                          command= lambda: client.connect_to_server("QUIT"))
    exit_button.pack(pady=(5,5))

    root.mainloop()

main()
