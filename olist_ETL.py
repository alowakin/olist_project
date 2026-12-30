from olist import *

orders = dfs["olist_orders_dataset"]
orders_items = dfs["olist_order_items_dataset"]
customers = dfs["olist_customers_dataset"]
payments = dfs["olist_order_payments_dataset"]
reviews = dfs["olist_order_reviews_dataset"]
products = dfs["olist_products_dataset"]
sellers = dfs["olist_sellers_dataset"]
geolocation = dfs["olist_geolocation_dataset"]

# Here I'm modifying the displaying setting for my table in python, especially
pd.set_option("display.max_columns", None)
pd.set_option("display.width",200)

# On this python file the goal is to make an ETL process Extract Transform and load the dataset into a database
# My first step would be, for each table record row, key column, missing values, duplicates and date column.

############## So let start ##################
#First dataset
## Let display the name of each dataset and the number of row and column that each dataset contain.

for name, df in dfs.items():
    print(name,df.shape)
    print(df.index)
    print(df.columns)
    print(df.select_dtypes)

# Displaying the record of the row and columns and displaying those variables who have duplicates and missing values.
summary = []

for name, df in dfs.items():
    rows, cols = df.shape
    missing_values = df.isna().sum().sum()
    duplicate_values = df.duplicated().sum()
    summary.append({"table": name,
                    "rows": rows,
                    "columns": cols,
                    "missing_values": missing_values,
                    "duplicate_values": duplicate_values} )

summary_df = pd.DataFrame(summary)

print(summary_df)

## After print the summary table I noticed that there are few of the variable who has missing values such as
############### olist_orders_dataset, olist_order_reviews_dataset  and  olist_products_dataset#####################
## and one have a duplicate value which is :  olist_geolocation_dataset
## So my goal is to first clean all the data by deleting the duplicate values from olist_geolocation_dataset
## Then I will convert every timestamp columns to real dates


#######################Deduplicate geolocation , which has many rows per zip code.#####################
duplicated_geolocation = dfs["olist_geolocation_dataset"].duplicated().sum()

print(f"The numbers of row duplicated in the olist geolocation dataset is {duplicated_geolocation}")

zip_code_duplicated = dfs["olist_geolocation_dataset"].duplicated(subset=["geolocation_zip_code_prefix"]).sum()

print(f"The number of row duplicated as a Zip code is {zip_code_duplicated}")

## So let deleting the duplicate values from olist_geolocation_dataset

dfs["olist_geolocation_dataset"] = dfs["olist_geolocation_dataset"].drop_duplicates()


#let display for each data frame the data type of each column
for name, df in dfs.items():
   print(df.info())

##############Convert the order timestamp columns to real dates.####################################
## Convert the order timestamp columns to real dates
# Let create a list of the 5 columns data store time date.
date_orders_cols = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for col in date_orders_cols:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

# check the data type of the order table
dfs["olist_orders_dataset"].info()

## Convert the reviews timestamp columns to real dates
## Let create a list of the 2 columns data store time date.
date_reviews_cols = [
    "review_creation_date",
    "review_answer_timestamp"
]

for col in date_reviews_cols:
    reviews[col] = pd.to_datetime(reviews[col], errors= "coerce")

# check the data type of the reviews table
reviews.info()

## Convert the order items timestamp columns to real dates
## Let's create a list of the 1 column data store time date.
date_orders_items_cols = [
    "shipping_limit_date"
]

for col in date_orders_items_cols:
    orders_items[col] = pd.to_datetime(orders_items[col], errors="coerce")

# check the data type of the orders items tables
orders_items.info()



#################### Aggregate geolocation dataset ###############
geolocation_aggregate = (dfs["olist_geolocation_dataset"]
                                    .groupby("geolocation_zip_code_prefix")
                                    .agg(
                                        lat=("geolocation_lat", "median"),
                                        lng=("geolocation_lng", "median"),
                                        city=("geolocation_city", "first"),
                                        state=("geolocation_state", "first"),
                                    )
                                    .reset_index()
                                )

print(geolocation_aggregate.head(3))


#################### Order Block ###############

## Aggregate payment

payment_agg= (payments
                 .groupby("order_id")
                    .aggregate(
                        payment_total= ("payment_value", "sum"),
                        payment_types_count = ("payment_sequential", "count"),
                        max_installments = ("payment_installments", "max"),
                        payment_types = ("payment_type", "nunique"),
                                    )
                        .reset_index())

print(payment_agg.head(3))

orders = orders.merge(payment_agg, how="left", on="order_id")

## Let's append to the order dataset the delivery_days, delay_days and if the delivery was late or no which will be boolean

orders["delivery_days"] = (orders["order_delivered_customer_date"] -
                     orders["order_purchase_timestamp"]).dt.days

orders["delay_days"] = (orders["order_delivered_customer_date"] -
                     orders["order_estimated_delivery_date"]).dt.days

delivered = orders["order_delivered_customer_date"].notna()
orders["is_late"] = ((orders["order_delivered_customer_date"] >
                     orders["order_estimated_delivery_date"])
                     .astype("Int64")
                     .where(delivered))

print(orders.head(3))

## let verify if the order ID is unique or not
print(orders["order_id"].is_unique)

## let define if the delivery was lat or no

#################### Aggregate order by review_score ###############

## Let flag the comment on the review
reviews = dfs["olist_order_reviews_dataset"]

reviews["has_comment"] = reviews["review_comment_message"].notna().astype("Int64")


review_agg = (reviews.groupby("order_id")
              .agg(review_score=("review_score", "mean"),
                   has_comment=("has_comment", "max"),
                   review_count=("review_id", "count"))
              .reset_index())

orders = orders.merge(review_agg, how="left", on="order_id")
orders["has_comment"].dtype

## Create the function that will help us to create a columns to show if an order get a score or comment
def get_review_status(row):
    if pd.isna(row["review_score"]):
        return "no_review"
    elif row["has_comment"] == 0:
        return "score_only"
    else:
        return "score_and_comment"

orders["review_status"] = orders.apply(get_review_status, axis=1)
print(orders.head(3))

print((review_agg["review_count"] > 1).sum())

orders.info()


####################### Join Table #################
####################### Join the category translation table, since category names are in Portuguese.#################
dfs["olist_products_enriched"] = products.merge(dfs["product_category_name_translation"],
                                   how = "left",
                                   on = "product_category_name"
                                   )

print(dfs["olist_products_enriched"].head(2))
print(dfs["olist_products_enriched"].isna().sum())
print(dfs["olist_products_enriched"].shape)

################3. Products
## Let fill the missing English category: Portuguese name first, then unknown.
products_enriched = dfs["olist_products_enriched"]

products_enriched["product_category_name_english"] = (
    products_enriched["product_category_name_english"]
    .fillna(products_enriched["product_category_name"])   # 1st: use the Portuguese name
    .fillna("unknown")                       # 2nd: anything still empty
)
print(products_enriched.head(2))
print(products_enriched["product_category_name_english"].isna().sum())   # should be 0

print(products_enriched["product_id"].is_unique)

#################### Order Items############
## Add item_total = price + freight_value.

orders_items["item_total"] = orders_items["price"] + orders_items["freight_value"]

print(orders_items.head(2))



####################### Join the order items, with the product dataset.#################
products_small = dfs["olist_products_enriched"][["product_id", "product_category_name_english"]]

dfs["order_items_enriched"] = dfs["olist_order_items_dataset"].merge(products_small,
                                   how = "left",
                                   on = "product_id"
                                   )

print(dfs["order_items_enriched"].head(2))
print(dfs["order_items_enriched"].isna().sum())

## let if the order_id and order_item_id is unique
print(orders_items.duplicated(subset=["order_id", "order_item_id"]).sum())

##############Customers and sellers
## let clean the city and state if there is space

customers["customer_city"] = customers["customer_city"].str.strip().str.lower()
customers["customer_state"] = customers["customer_state"].str.strip().str.upper()

print(customers.head(2))

##let check if customer_id and seller_id is unique
print(customers["customer_id"].is_unique)
print(sellers["seller_id"].is_unique)

############################ Let create now a date table##########
start = orders["order_purchase_timestamp"].min().normalize()
end = max(orders["order_delivered_customer_date"].max(),
          orders["order_estimated_delivery_date"].max()).normalize()

dim_date = pd.DataFrame({"date": pd.date_range(start, end, freq="D")})

dim_date["date_key"] = dim_date["date"].dt.strftime("%Y%m%d").astype(int)
dim_date["year"] = dim_date["date"].dt.year
dim_date["month"] = dim_date["date"].dt.month
dim_date["month_name"] = dim_date["date"].dt.month_name()
dim_date["quarter"] = dim_date["date"].dt.quarter
dim_date["day_of_week"] = dim_date["date"].dt.day_of_week
dim_date["day_name"] = dim_date["date"].dt.day_name()
dim_date["is_weekend"] = (dim_date["day_of_week"] >= 5).astype(int)

dim_date.info()

print(dim_date.head(2))
print(dim_date.max())

## Let create the fact_order table


fact_order = orders[[
    "order_id", "customer_id", "order_status",
    "order_purchase_timestamp", "order_approved_at",
    "order_delivered_carrier_date", "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "delivery_days", "delay_days", "is_late",
    "payment_total", "payment_types_count", "max_installments", "payment_types",
    "review_score", "has_comment", "review_count", "review_status",
    ]].copy()

fact_order["purchase_date_key"] = (
    orders["order_purchase_timestamp"].dt.strftime("%Y%m%d").astype(int)
)

fact_order.info()
print(fact_order.head(2))

## Let create the fact_order_items table
fact_order_items = orders_items[[
    "order_id", "order_item_id", "product_id",
    "seller_id", "shipping_limit_date",
    "price", "freight_value", "item_total"
    ]].copy()

fact_order_items.info()
print(fact_order_items.head(2))

## Let create the dim customer table
dim_customer = customers[[
    "customer_id", "customer_unique_id", "customer_zip_code_prefix",
    "customer_city", "customer_state"
    ]].copy()

dim_customer.info()
print(dim_customer.head(2))

## Let create the dim seller table

dim_seller = sellers[[
    "seller_id", "seller_zip_code_prefix",
    "seller_city", "seller_state"
    ]].copy()

dim_seller.info()
print(dim_seller.head(2))

## Let create the dim seller table

dim_product = products_enriched[[
    "product_id", "product_category_name",
    "product_name_lenght", "product_description_lenght",
    "product_photos_qty","product_weight_g","product_length_cm","product_height_cm",
    "product_width_cm","product_category_name_english"
    ]].copy()

dim_product.info()
print(dim_product.head(2))

## Let create the dim geolocation table

dim_geolocation = geolocation_aggregate[[
    "geolocation_zip_code_prefix", "lat",
    "lng", "city", "state"
    ]].copy()

dim_geolocation.info()
print(dim_geolocation.head(2))


load_plan = [
    ("dim_customer", dim_customer),
    ("dim_seller", dim_seller),
    ("dim_product", dim_product),
    ("dim_geolocation", dim_geolocation),
    ("dim_date", dim_date),
    ("fact_order", fact_order),
    ("fact_order_items", fact_order_items),
]

for table_name, df in load_plan:
    df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=5000)
    print(table_name, len(df), "rows loaded")
