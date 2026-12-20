# Smart Vending Machine

A client–server vending machine app in Python. A Tkinter desktop GUI (the client) talks to a server over TCP sockets, and the server keeps products, stock and the cart in a SQLite database.

Built for **CST1510 – Programming for Data Communication and Networks** (Middlesex University Mauritius, Year 1, April term 2025).

### ▶ [Try the live demo in your browser](https://01loh1t.github.io/smart-vending-machine/)

The demo is a JavaScript version of the same app, so it runs without installing anything. It shows the messages the client and server would send each other. The real Python app is in this repo, and you can run it with the steps below.

![Smart Vending Machine GUI](docs/screenshot.png)

## Features

- **View products:** lists every product with its price and stock, and draws a live stock chart with Matplotlib.
- **Add to cart:** checks the product ID and quantity, checks stock on the server, then reserves the items.
- **View cart:** shows each item, its quantity, unit price and line total.
- **Cancel transaction:** empties the cart and puts the stock back.
- **Checkout:** prints a transaction summary with a subtotal and clears the cart.
- **Input validation:** empty, non-numeric or negative quantities are caught before anything is sent to the server.

## Tech stack

| Area | Used |
|---|---|
| Language | Python 3.12+ |
| Networking | `socket` (TCP/IPv4) with a simple text protocol |
| Database | SQLite (`sqlite3`), schema and sample data in `shop.sql` |
| GUI | Tkinter |
| Charts | Matplotlib, embedded in Tkinter |
| Design | OOP (`Client` and `Server` classes), UML class and use case diagrams |

## How it works

The client sends one command per connection, and the server replies with plain text, using `|` between fields:

| Command | What the server does |
|---|---|
| `VIEW` | Sends all rows from `Products` |
| `ADD` | Receives a product ID and quantity, checks stock, inserts into `CartTransactions` and lowers the stock |
| `CART` | Sends the cart joined with product names and prices |
| `CANCEL` | Restores stock for every cart item and clears the cart |
| `CHECKOUT` | Sends the purchase summary and clears the cart |

On first start, the server creates `shopping_system.db` from `shop.sql`, with six sample products.

<details>
<summary>UML diagrams</summary>

**Class diagram**

![Class diagram](docs/class-diagram.png)

**Use case diagram**

![Use case diagram](docs/use-case-diagram.png)

</details>

## Running it

You need Python 3.12 or newer (the GUI uses f-string syntax added in 3.12). Tkinter comes with the standard Python installer on Windows and macOS.

```bash
git clone https://github.com/01loh1t/smart-vending-machine.git
cd smart-vending-machine
pip install -r requirements.txt
```

Open two terminals in the project folder.

```bash
# Terminal 1: start the server first
python serverwithdb.py

# Terminal 2: start the GUI
python clientwithdb.py
```

Run both from inside the project folder, because the server looks for `shop.sql` there. To reset the products and stock, delete `shopping_system.db` and restart the server.

## What I learned

The project was built in stages: a text-file version first, then an OOP refactor, then client–server networking, then the SQLite database, and finally the GUI. Along the way I learned:

- how TCP sockets send and receive data between two programs
- how to replace text files with a relational database and parameterised SQL queries
- how to structure code into classes
- how to build an event-driven GUI and embed a Matplotlib chart in it

## Known limitations and next steps

- The server handles one client at a time. Threading would let several machines connect at once.
- All clients share one cart, because the cart isn't tied to a session or user.
- Short `sleep()` calls separate messages on the socket. A proper message format (for example length-prefixed or JSON messages) would be more reliable.
- The product list and chart only refresh when you click **View Products**. They could refresh automatically.
