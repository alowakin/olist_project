import tempfile
from pathlib import Path
import pandas as pd
from kaggle.api.kaggle_api_extended import KaggleApi


api = KaggleApi()
api.authenticate()

#extract the data

def extract (slug: str = "olistbr/brazilian-ecommerce") -> dict[str, pd.DataFrame]:
    with tempfile.TemporaryDirectory() as tmp:
        api.dataset_download_files(slug, path= "Olist/data", unzip=True)
        return {p.stem: pd. read_csv(p) for p in Path(tmp).glob("*.csv")}

tables = extract()




