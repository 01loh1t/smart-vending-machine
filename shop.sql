-- Create the Products table
CREATE TABLE IF NOT EXISTS Products (
    productID INTEGER PRIMARY KEY AUTOINCREMENT, -- Unique identifier for each product
    productName TEXT NOT NULL,                  -- Name of the product
    price REAL NOT NULL,                        -- Price of the product
    stock INTEGER NOT NULL                      -- Available stock for the product
);

-- Create the CartTransactions table
CREATE TABLE IF NOT EXISTS CartTransactions (
    transactionID INTEGER PRIMARY KEY AUTOINCREMENT, -- Unique identifier for each transaction
    productID INTEGER NOT NULL,                      -- The ID of the product in the transaction
    quantity INTEGER NOT NULL,                       -- Quantity of the product in the transaction
    totalPrice REAL NOT NULL,                        -- Total price for the transaction
    transactionDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Timestamp of the transaction
    FOREIGN KEY (productID) REFERENCES Products(productID) -- Foreign key linking to Products table
);

-- Insert sample data into the Products table
INSERT INTO Products (productName, price, stock)
VALUES
    ('eCookbooks', 7.99, 25),
    ('Digital Planners', 10.99, 15),
    ('Workout Guides', 8.99, 50),
    ('Digital Art Prints', 7.99, 30),
    ('Business Cards', 4.99, 10),
    ('Study Notes', 1.99, 70);