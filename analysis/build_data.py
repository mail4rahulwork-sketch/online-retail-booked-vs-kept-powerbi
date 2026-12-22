"""Clean the UCI Online Retail file and write the two small tables the report uses.
Usage: python build_data.py online-retail-dataset.csv ../data"""
import sys
from pathlib import Path
import pandas as pd

src, out = sys.argv[1], Path(sys.argv[2])
NOT_PRODUCTS = {"POST","DOT","M","D","S","C2","BANK CHARGES","AMAZONFEE","CRUK","B","PADS"}

d = pd.read_csv(src, dtype={"InvoiceNo": str, "StockCode": str, "CustomerID": "Int64"},
                encoding="utf-8", encoding_errors="replace")
d["When"] = pd.to_datetime(d.InvoiceDate, format="%m/%d/%Y %H:%M")
d = d.drop_duplicates()
# C556445 reverses order 556444 (60 baskets keyed at 649.50 each) but was booked under "M" (Manual).
# Give it the basket's product code, otherwise the wrong order stays in sales.
d.loc[d.InvoiceNo == "C556445", "StockCode"] = "22502"
code = d.StockCode.str.upper().str.strip()
d = d[~code.isin(NOT_PRODUCTS) & ~code.str.startswith("GIFT")]
d = d[d.UnitPrice > 0].copy()
d["Type"] = d.InvoiceNo.str.startswith("C").map({True: "Cancellation", False: "Sale"})
d = d[(d.Type == "Cancellation") | (d.Quantity > 0)]
d["Value"] = d.Quantity * d.UnitPrice
d["Date"] = d.When.dt.date

orders = (d.groupby(["InvoiceNo", "Type", "Date", "Country"], as_index=False)
            .agg(CustomerID=("CustomerID", "first"), Units=("Quantity", "sum"), Value=("Value", "sum")))
orders["Value"] = orders.Value.round(2)
# Same customer, same day, same amount, opposite sign = an order that never really happened.
key = ["CustomerID", "Date", "AbsValue"]
orders["AbsValue"] = orders.Value.abs()
known = orders[orders.CustomerID.notna() & (orders.AbsValue > 0)]
both = known.groupby(key).Type.nunique()
both = both[both == 2].reset_index()[key].assign(SameDayReversal="Yes")
orders = orders.merge(both, on=key, how="left").drop(columns="AbsValue")
orders["SameDayReversal"] = orders.SameDayReversal.fillna("No")
orders.to_csv(out / "orders.csv", index=False)

d["Month"] = d.When.dt.to_period("M").dt.start_time.dt.date
d["StockCode"] = d.StockCode.str.upper()
name = d[d.Type == "Sale"].groupby("StockCode").Description.agg(lambda s: s.mode().iat[0] if len(s.mode()) else "")
p = d.groupby(["StockCode", "Month", "Type"], as_index=False).agg(Units=("Quantity", "sum"), Value=("Value", "sum"))
p["Product"] = p.StockCode.map(name).fillna("Unknown").str.strip().str.title()
p["Value"] = p.Value.round(2)
rank = p[p.Type == "Sale"].groupby("StockCode").Value.sum().rank(ascending=False, method="first").astype(int)
products = p.groupby("StockCode", as_index=False).Product.first()
products["BookedRank"] = products.StockCode.map(rank).fillna(9999).astype(int)
products["Product"] = products.Product.str.replace(" ,", ",").str.replace("'S ", "'s ")
products.to_csv(out / "products.csv", index=False)
p[["StockCode", "Month", "Type", "Units", "Value"]].to_csv(out / "product_month.csv", index=False)
