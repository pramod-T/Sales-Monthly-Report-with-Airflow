import pandas as pd

def preprocess():

    print("preprocessing started")

    df = pd.read_csv(r"/opt/airflow/data/orders.csv")

    out = df.copy()

    # 1) Check duplicates by order id and delete (keep first occurrence)
    out = out.drop_duplicates(subset=["id"], keep="first")

    # 2) order_date -> year, month, quarter
    out["order_date"] = pd.to_datetime(out["order_date"], errors="coerce")
    out["year"] = out["order_date"].dt.year
    out["month"] = out["order_date"].dt.month
    out["quarter"] = out["order_date"].dt.quarter

    # 3) ship_mode trim whitespace + handle nulls
    out["ship_mode"] = (
        out["ship_mode"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .fillna("Unknown")
    )

    # 4) sales convert to numeric
    
    out["sales"] = pd.to_numeric(out["sales"], errors="coerce")

    out.to_csv(r"/opt/airflow/data/cleaned_orders.csv",index=False)
    print("preprocess finished")

