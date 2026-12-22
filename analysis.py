"""Commercial intelligence from UCI Online Retail transaction lines."""
from pathlib import Path
import argparse, hashlib, json, sqlite3, urllib.request, zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dashboard_builder import build_dashboard
ROOT=Path(__file__).resolve().parent
SOURCE="https://archive.ics.uci.edu/static/public/352/online+retail.zip"

def analyse(raw):
    required=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"]
    assert set(required).issubset(raw.columns)
    raw=raw[required].copy()
    raw["InvoiceNo"]=raw.InvoiceNo.astype(str)
    raw["InvoiceDate"]=pd.to_datetime(raw.InvoiceDate,errors="raise")
    raw["Quantity"]=pd.to_numeric(raw.Quantity,errors="raise")
    raw["UnitPrice"]=pd.to_numeric(raw.UnitPrice,errors="raise")
    # Duplicate-looking invoice lines may be genuine; retain and report rather than silently remove.
    audit={"raw_lines":len(raw),"exact_duplicate_like_lines":int(raw.duplicated().sum()),"missing_customer_lines":int(raw.CustomerID.isna().sum()),"nonpositive_price_lines":int((raw.UnitPrice<=0).sum())}
    # Keep regular product/charge sales and negative netting lines, exclude zero/negative price, zero quantity and mismatched C signs.
    valid=raw[(raw.UnitPrice>0)&(raw.Quantity!=0)&~(raw.InvoiceNo.str.upper().str.startswith("C")&(raw.Quantity>0))].copy()
    audit["retained_lines"]=len(valid);audit["excluded_lines"]=len(raw)-len(valid)
    valid["month"]=valid.InvoiceDate.dt.to_period("M").astype(str)
    valid["line_value"]=valid.Quantity*valid.UnitPrice
    valid["gross_gbp"]=valid.line_value.clip(lower=0)
    valid["returns_gbp"]=-valid.line_value.clip(upper=0)
    valid["sale_invoice"]=valid.InvoiceNo.where(valid.Quantity>0)
    valid["return_invoice"]=valid.InvoiceNo.where(valid.Quantity<0)
    out=valid.groupby(["month","Country"],as_index=False).agg(gross_gbp=("gross_gbp","sum"),returns_gbp=("returns_gbp","sum"),net_gbp=("line_value","sum"),sales_orders=("sale_invoice","nunique"),return_invoices=("return_invoice","nunique"),lines=("InvoiceNo","size")).rename(columns={"Country":"country"})
    out["aov_gbp"]=np.where(out.sales_orders>0,out.gross_gbp/out.sales_orders,0)
    out["returns_pct"]=np.where(out.gross_gbp>0,100*out.returns_gbp/out.gross_gbp,0)
    assert np.allclose(out.net_gbp,out.gross_gbp-out.returns_gbp)
    # Avoid summing country distinct-order counts unless invoice-country uniqueness is verified.
    assert valid.groupby("InvoiceNo").Country.nunique().max()==1
    known=valid[(valid.Quantity>0)&valid.CustomerID.notna()].copy()
    cutoff=raw.InvoiceDate.max().normalize()+pd.Timedelta(days=1)
    rfm=known.groupby("CustomerID").agg(last=("InvoiceDate","max"),orders=("InvoiceNo","nunique"),gross=("gross_gbp","sum"))
    rfm["recency_days"]=(cutoff-rfm["last"].dt.normalize()).dt.days
    # Transparent deterministic business-rule segments, not trained clusters.
    rfm["segment"]=np.select([(rfm.recency_days<=90)&(rfm.orders>=3),rfm.recency_days<=90,rfm.orders>=3],["Recent repeat","Recent occasional","Lapsed repeat"],default="Lapsed occasional")
    segments=rfm.groupby("segment",as_index=False).agg(customers=("orders","size"),orders=("orders","sum"),gross_gbp=("gross","sum"),median_recency_days=("recency_days","median"))
    audit["known_purchasing_customers"]=len(rfm);audit["date_start"]=str(raw.InvoiceDate.min());audit["date_end"]=str(raw.InvoiceDate.max())
    return out,segments,audit

def main(raw_dir):
    raw_dir.mkdir(parents=True,exist_ok=True); path=raw_dir/"retail.zip"
    if not path.exists(): urllib.request.urlretrieve(SOURCE,path)
    with zipfile.ZipFile(path) as z:
        with z.open(next(n for n in z.namelist() if n.lower().endswith(".xlsx"))) as f:
            raw=pd.read_excel(f,engine="openpyxl")
    df,seg,audit=analyse(raw)
    audit.update(source=SOURCE,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),licence="CC BY 4.0; Chen (2015), doi:10.24432/C5BW33")
    numeric=df.select_dtypes("number").columns; df[numeric]=df[numeric].round(4)
    df.to_csv(ROOT/"country_month.csv",index=False);seg.to_csv(ROOT/"customer_segments.csv",index=False)
    (ROOT/"source_manifest.json").write_text(json.dumps(audit,indent=2))
    with sqlite3.connect(ROOT/"analytics.sqlite") as c:
        df.to_sql("country_month",c,if_exists="replace",index=False);seg.to_sql("customer_segments",c,if_exists="replace",index=False)
    m=df.groupby("month",as_index=False)[["gross_gbp","returns_gbp","net_gbp","sales_orders"]].sum();m.to_csv(ROOT/"monthly_summary.csv",index=False)
    fig,ax=plt.subplots(1,2,figsize=(13,5.8),layout="constrained")
    fig.suptitle("UK online retail | Sales and customer segmentation",fontsize=17,fontweight="bold")
    ax[0].bar(m.month,m.gross_gbp/1e6,color="#007b75",label="Gross")
    ax[0].plot(m.month,m.net_gbp/1e6,"o-",color="#ca6d39",label="Net");ax[0].tick_params(axis="x",rotation=55)
    ax[0].set_ylabel("GBP millions");ax[0].legend();ax[0].set_title("Monthly value (Dec 2011 is partial)")
    s=seg.sort_values("customers");ax[1].barh(s.segment,s.customers,color="#1d607d");ax[1].set_title("Identified purchasing customers");ax[1].set_xlabel("Customer count")
    fig.savefig(ROOT/"overview.png",dpi=150);plt.close(fig)
    fields=[{"key":k,"label":l,**({"format":"currency"} if k.endswith("_gbp") else {"format":"pct"} if k.endswith("_pct") else {})} for k,l in [("country","Country"),("gross_gbp","Gross sales"),("returns_gbp","Negative-line value"),("net_gbp","Net value"),("sales_orders","Sales invoices"),("aov_gbp","Gross invoice value"),("returns_pct","Negative / gross %")]]
    build_dashboard(ROOT/"dashboard.html",title="Commercial performance",subtitle="UCI UK online retailer · historical transaction lines · December 2011 is partial · GBP",data=df.to_dict("records"),filter_field="month",label_field="country",value_field="net_gbp",value_label="Net transaction value",cards=[{"label":"Gross value","key":"gross_gbp","format":"currency"},{"label":"Net value","key":"net_gbp","format":"currency"},{"label":"Sales invoices","key":"sales_orders"},{"label":"Negative-line / gross value","key":"returns_gbp","den":"gross_gbp","mode":"ratio","format":"pct"}],fields=fields)
    print(json.dumps(audit,indent=2));print(m.to_string(index=False));print(seg.to_string(index=False));print("TOTAL",df[["gross_gbp","returns_gbp","net_gbp","sales_orders"]].sum().to_dict())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--raw-dir",type=Path,default=ROOT/"raw");main(p.parse_args().raw_dir)
