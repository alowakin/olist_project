# Olist E-Commerce ETL Pipeline

An end-to-end ETL project that takes the raw Olist Brazilian e-commerce data from Kaggle, cleans and models it as a star schema, and loads it into PostgreSQL. The warehouse then feeds a Power BI dashboard on delivery performance and customer satisfaction.

## Overview

| | |
|---|---|
| **Source** | Olist Brazilian E-Commerce Public Dataset (Kaggle), 9 relational CSV files, about 100k orders from 2016 to 2018 |
| **Target** | PostgreSQL database `olist_dw` (star schema, 2 fact tables and 5 dimensions) |
| **Language and libraries** | Python, pandas, SQLAlchemy, psycopg2 |
| **Consumers** | Power BI dashboard and a late-delivery prediction model (in progress) |

## Pipeline

```
Kaggle API  ->  data/ (raw CSVs, never modified)  ->  pandas transform  ->  PostgreSQL  ->  Power BI
   Extract            Raw layer                        Transform              Load            Serve
```

1. **Extract:** download the 9 CSV files with the Kaggle API into the `data/` folder. The raw files are kept unchanged.
2. **Transform:** clean the data, derive columns, aggregate payments, reviews and geolocation to the right grain, and build the fact and dimension tables.
3. **Load:** create the tables from `schema.sql`, then load the dimensions first and the facts last.

## Project structure

| File | Purpose |
|---|---|
| `olist.py` | Extract step: reads the 9 CSVs into a dictionary of DataFrames (`dfs`) |
| `olist_ETL.py` | Transform step: cleaning, derived columns, aggregations, final fact and dimension tables |
| `schema.sql` | PostgreSQL table definitions (keys, types, foreign keys) |
| `create_table.py` | Connects to PostgreSQL and runs `schema.sql` |
| `load.py` | Loads each DataFrame into its table in dependency order |

## Data model (star schema)

The grain of each table is stated explicitly. Payments and reviews are aggregated to one row per order **before** joining, to avoid row fan-out and double counting.

| Table | Type | Grain (one row is one...) | Key |
|---|---|---|---|
| `fact_order` | Fact | order | `order_id` |
| `fact_order_items` | Fact | item within an order | `(order_id, order_item_id)` |
| `dim_customer` | Dimension | `customer_id` (one account per order) | `customer_id` |
| `dim_seller` | Dimension | seller | `seller_id` |
| `dim_product` | Dimension | product | `product_id` |
| `dim_geolocation` | Dimension | zip code prefix | `geolocation_zip_code_prefix` |
| `dim_date` | Dimension | calendar day | `date_key` (YYYYMMDD) |

Relationships (all many-to-one from the fact side):
- `fact_order_items` -> `fact_order`, `dim_product`, `dim_seller`
- `fact_order` -> `dim_customer`, `dim_date` (through `purchase_date_key`)

## Transformations

- **Dates:** converted all timestamp columns (orders, reviews, order items) to real datetimes.
- **Delivery metrics:** `delivery_days` (delivered minus purchased), `delay_days` (delivered minus estimated), `is_late` (1 if delivered after the estimate). `is_late` stays null for orders that were never delivered, so they are not mislabeled as on time.
- **Payments:** aggregated to one row per order: total value, number of payments, maximum installments and number of payment types.
- **Reviews:** aggregated to one row per order, with `review_score`, `has_comment` and `review_count`. A three-value `review_status` column (`no_review`, `score_only`, `score_and_comment`) separates orders without a review from reviews without a comment.
- **Products:** joined to the English category name; missing English names fall back to the Portuguese name, then to `unknown`.
- **Order items:** added `item_total` (price plus freight).
- **Geolocation:** removed exact duplicate rows, then aggregated to one row per zip prefix using the median latitude and longitude.
- **Customers:** trimmed and standardized city and state text.
- **Date dimension:** generated one row per day covering all order, delivery and estimated delivery dates.

## Data quality decisions

- **Nulls are kept and explained, not deleted.** Missing delivery dates belong to orders that were canceled or not delivered. Missing review comments are optional text. Missing product metadata is kept so the order items that reference those products stay in the fact table.
- **Geolocation duplicates:** only rows identical in every column were removed. Rows with the same zip prefix but different coordinates were aggregated with the median, not deleted.
- **Multiple reviews per order:** 547 orders have more than one review. Their scores are averaged to keep one row per order.
- **Item key:** a product bought twice in one order produces two rows, so the key is `(order_id, order_item_id)`, not `(order_id, product_id)`.
- **Zip codes:** a customer or seller zip prefix without a match in `dim_geolocation` simply has no coordinates. No foreign key is enforced on zip prefixes.

## Validation

Checks run before loading: primary keys are unique, foreign keys exist in their parent tables, row counts match the sources, no negative prices, and no delivery date earlier than the purchase date. The PostgreSQL foreign keys also reject any row that points to a missing parent.

## Loaded row counts

| Table | Rows |
|---|---|
| `dim_customer` | 99,441 |
| `dim_seller` | 3,095 |
| `dim_product` | 32,951 |
| `dim_geolocation` | 19,015 |
| `dim_date` | 800 |
| `fact_order` | 99,441 |
| `fact_order_items` | 112,650 |

## How to run

1. Install the dependencies: `pandas`, `sqlalchemy`, `psycopg2` and the Kaggle package.
2. Put your Kaggle API credentials in `~/.kaggle/kaggle.json` (never commit this file).
3. Install PostgreSQL and create an empty database named `olist_dw`.
4. Run `olist.py` (extract) and `olist_ETL.py` (transform).
5. Run `create_table.py` to create the tables from `schema.sql`.
6. Run `load.py` to load the dimensions first, then the facts. The scripts ask for the database password when they run, so no password is stored in the code.

To start over, re-run `create_table.py`. Its `DROP TABLE` statements reset the schema.

## Next steps

- Power BI dashboard on delivery performance and customer satisfaction.
- Late-delivery prediction model, with a baseline and a tree model compared on precision and recall.

## Data source and credits

Dataset: Olist Brazilian E-Commerce Public Dataset, published on Kaggle by Olist (license CC BY-NC-SA 4.0). This project is for learning and portfolio purposes.
