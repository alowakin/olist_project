import pandas as pd
import numpy as np
from pathlib import Path

import glob as gb

path = 'Olist/data/'
olist_all_files = gb.glob(path + "/*.csv")

#List to store Olist data frames
dfs = {}

#df_olist_customers = pd.read_csv('Olist/data/olist_customers_dataset.csv')

for filename in olist_all_files:
    name = Path(filename).stem
    dfs[name] = pd.read_csv(filename)


#let print out some of the head of our customer dataset of Olist
print(dfs["olist_customers_dataset"].head())

print(dfs.items())

#Instaead of printed each data we can use the for loop to print every dataset
for name, df in dfs.items():
    # Here I'm displayng the name of the dataset an the numbe of row and colunm that it contain in the dataset
    print(name, df.shape)

    # Here I'm displayng the head and the first three row of each dataset
    print(df.head(3))

    # Here my code is to seperate each displaying by - multiple by 40
    print("-" * 40)


