DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_order;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_geolocation;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_seller;
DROP TABLE IF EXISTS dim_customer;

-- Customer table created

CREATE TABLE dim_customer (
    customer_id               VARCHAR(32) NOT NULL PRIMARY KEY,
    customer_unique_id        VARCHAR(32) NOT NULL,
    customer_zip_code_prefix  INTEGER,
    customer_city             TEXT,
    customer_state            CHAR(2)
);


--Dim seller table created
CREATE TABLE dim_seller (
    seller_id                      VARCHAR(32) NOT NULL PRIMARY KEY,
    seller_zip_code_prefix         INTEGER,
    seller_city                    TEXT,
    seller_state                   CHAR(2)
    );


--Dim product table created

CREATE TABLE dim_product(
    product_id                    VARCHAR(32) NOT NULL PRIMARY KEY,
    product_category_name         TEXT,
    product_name_lenght           INTEGER,
    product_description_lenght    INTEGER,
    product_photos_qty            INTEGER,
    product_weight_g              INTEGER,
    product_length_cm             INTEGER,
    product_height_cm             INTEGER,
    product_width_cm              INTEGER,
    product_category_name_english TEXT
    );
    
--Dim geolocation table created

CREATE TABLE dim_geolocation(
    geolocation_zip_code_prefix   INTEGER NOT NULL PRIMARY KEY,
    lat                           NUMERIC(9,6),
    lng                           NUMERIC(9,6),
    city                          TEXT,
    state                         CHAR(2)
    );
    
--Dim date table created

CREATE TABLE dim_date(
    date                          DATE,
    date_key                      INTEGER NOT NULL PRIMARY KEY,
    year                          INTEGER,
    month                         INTEGER,
    month_name                    TEXT,
    quarter                       INTEGER,
    day_of_week                   INTEGER,
    day_name                      TEXT,
    is_weekend                    INTEGER                   
    );
    
--Fact Order table created

CREATE TABLE fact_order (
    order_id                        VARCHAR(32) NOT NULL PRIMARY KEY,
    customer_id                     VARCHAR(32) NOT NULL REFERENCES dim_customer(customer_id),
    order_status                    TEXT,          
    order_purchase_timestamp        TIMESTAMP,
    order_approved_at               TIMESTAMP,
    order_delivered_carrier_date    TIMESTAMP,
    order_delivered_customer_date   TIMESTAMP,
    order_estimated_delivery_date   TIMESTAMP,
    delivery_days                   INTEGER,
    delay_days                      INTEGER,
    is_late                         SMALLINT,
    payment_total                   NUMERIC(10,2),
    payment_types_count             INTEGER,
    max_installments                INTEGER,
    payment_types                   INTEGER,
    review_score                    NUMERIC(3,2),
    has_comment                     SMALLINT,
    review_count                    INTEGER,
    review_status                   TEXT,
    purchase_date_key               INTEGER REFERENCES dim_date(date_key)
    );


--Fact order items table created
CREATE TABLE fact_order_items (
    order_id                        VARCHAR(32) NOT NULL REFERENCES fact_order(order_id),
    order_item_id                   INTEGER NOT NULL,
    product_id                      VARCHAR(32) REFERENCES dim_product(product_id),
    seller_id                       VARCHAR(32) REFERENCES dim_seller(seller_id),
    shipping_limit_date             TIMESTAMP,
    price                           NUMERIC(10,2),
    freight_value                   NUMERIC(10,2),
    item_total                      NUMERIC(10,2),
    PRIMARY KEY (order_id, order_item_id)
    )