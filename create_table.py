
import os
from pathlib import Path
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import URL
from getpass import getpass

password = getpass("Postgres password: ")

url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password = password,
    host="localhost",
    port=5432,
    database="olist_dw",
)
engine = create_engine(url)

with engine.begin() as conn:
    conn.execute(text(Path("schema.sql").read_text(encoding="utf-8")))
    
print(inspect(engine).get_table_names())



