-- =====================================================================
-- NaijaMart Inventory Management Database
-- Run in MySQL Workbench or the mysql CLI:  mysql -u root -p < naijamart_inventory.sql
-- =====================================================================


-- ---------------------------------------------------------------------
-- 1. DATABASE CREATION
-- ---------------------------------------------------------------------
CREATE DATABASE IF NOT EXISTS naijamart_db;
USE naijamart_db;


-- ---------------------------------------------------------------------
-- 2. TABLE CREATION
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    id          INT             NOT NULL AUTO_INCREMENT,
    name        VARCHAR(100)    NOT NULL,
    description TEXT            NOT NULL,
    category    VARCHAR(100)    NOT NULL,
    price       DECIMAL(10,2)   NOT NULL DEFAULT 0.00,
    quantity    INT             NOT NULL DEFAULT 0,
    created_at  TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE (name)
);

-- Show the table structure (screenshot this)
SHOW TABLES;
DESCRIBE products;


-- ---------------------------------------------------------------------
-- 3. INSERT RECORDS (12 products)
-- ---------------------------------------------------------------------
INSERT INTO products (name, description, category, price, quantity) VALUES
('Mama Gold Rice 50kg',            'Premium parboiled long grain rice, 50kg bag',          'Grains and Foodstuff', 78000.00,  25),
('Indomie Chicken Noodles (Carton)','Carton of 40 packs of Indomie chicken flavour noodles', 'Noodles and Pasta',    9800.00,  60),
('Golden Penny Spaghetti 500g',    'Spaghetti pasta, 500g pack',                            'Noodles and Pasta',    1200.00, 150),
('Kings Vegetable Oil 5L',         'Pure vegetable cooking oil, 5 litre bottle',            'Cooking Oil',         14500.00,  40),
('Peak Milk Powder 900g',          'Full cream powdered milk, 900g tin',                    'Beverages',            8200.00,   8),
('Coca-Cola 50cl (Crate of 12)',   'Crate of twelve 50cl Coca-Cola bottles',                'Beverages',            4200.00,  80),
('Samsung 43-inch Smart TV',       '43-inch full HD smart television',                      'Electronics',        345000.00,   5),
('Binatone Electric Kettle 1.7L',  '1.7 litre stainless steel electric kettle',             'Electronics',         18500.00,  12),
('Hypo Thick Bleach 1L',           'Thick household bleach, 1 litre',                       'Household Items',      1800.00,  70),
('Plastic Bucket with Lid 25L',    'Heavy duty 25 litre plastic bucket with lid',           'Household Items',      3500.00,   7),
('Gala Sausage Roll (Pack of 12)', 'Pack of 12 Gala sausage rolls',                         'Snacks',               3600.00,  90),
('Chin Chin 500g',                 'Crunchy fried chin chin snack, 500g pack',              'Snacks',               1500.00,  45);


-- ---------------------------------------------------------------------
-- 4. RETRIEVE RECORDS (SELECT)
-- ---------------------------------------------------------------------

-- 4.1 Retrieve all products
SELECT * FROM products;

-- 4.2 Retrieve only product names, prices and quantities
SELECT name, price, quantity FROM products;

-- 4.3 Retrieve products in a particular category
SELECT * FROM products WHERE category = 'Beverages';

-- 4.4 Retrieve products priced above N5,000
SELECT * FROM products WHERE price > 5000;

-- 4.5 Retrieve products with quantity below 10
SELECT * FROM products WHERE quantity < 10;


-- ---------------------------------------------------------------------
-- 5. SORTING AND LIMITING (ORDER BY and LIMIT)
-- ---------------------------------------------------------------------

-- 5.1 Products alphabetically by name
SELECT * FROM products ORDER BY name ASC;

-- 5.2 Products from most expensive to cheapest
SELECT * FROM products ORDER BY price DESC;

-- 5.3 The 5 cheapest products
SELECT * FROM products ORDER BY price ASC LIMIT 5;

-- 5.4 The 3 products with the highest stock quantities
SELECT * FROM products ORDER BY quantity DESC LIMIT 3;


-- ---------------------------------------------------------------------
-- 6. UPDATE RECORDS (always with WHERE)
-- ---------------------------------------------------------------------

-- 6.1 Update the price of a particular product (Kings Vegetable Oil 5L)
UPDATE products SET price = 15500.00 WHERE id = 4;

-- 6.2 Update the quantity of a product (Peak Milk Powder restocked)
UPDATE products SET quantity = 30 WHERE id = 5;

-- 6.3 Change the category of a particular product (Hypo Bleach)
UPDATE products SET category = 'Cleaning Supplies' WHERE id = 9;

-- Verify the updates
SELECT id, name, category, price, quantity FROM products WHERE id IN (4, 5, 9);


-- ---------------------------------------------------------------------
-- 7. DELETE RECORDS (always with WHERE)
-- ---------------------------------------------------------------------

-- 7.1 Delete a particular product using its ID (Chin Chin 500g)
DELETE FROM products WHERE id = 12;

-- 7.2 Retrieve all products to verify the deletion
SELECT * FROM products;
