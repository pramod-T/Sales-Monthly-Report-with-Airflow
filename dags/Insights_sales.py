import pandas as pd


def Insights_and_email(**context):

    print("Insights Function execucuting")

    df = pd.read_csv(r"/opt/airflow/data/cleaned_orders.csv")

    # total sales - we can use current year if you have data continuously in your orders excel.
    df = df[df["year"] == 2017] # only take current year data
    total_sales_this_year = df["sales"].sum()

    # total sales this month 
    This_month_sale = df[df["month"] == df["month"].max()]["sales"].sum()

    # last month sales
    last_month_sale = df[df["month"] == df["month"].max()-1]["sales"].sum()

    #Year-to-Date Sales Growth (MoM) - Month-over-Month Growth Percentage
    #how much sales changed compared to the previous month.
    #Shows whether momentum is increasing or slowing.
    monthly_sales = (
    df.groupby("month")["sales"]
      .sum()
      .reset_index()
      .sort_values("month")
    )

    monthly_sales["prev_month_sales"] = monthly_sales["sales"].shift(1)
    monthly_sales["mom_growth_pct"] = (
        (monthly_sales["sales"] - monthly_sales["prev_month_sales"])
        / monthly_sales["prev_month_sales"] * 100
    )

    latest_mom_growth = monthly_sales.iloc[-1]["mom_growth_pct"]


    #Average Order Value (AOV)
    #Higher AOV = better upselling / cross-selling.

    aov = df["sales"].mean()
    print("Average Order Value:", round(aov, 2))


    #Revenue Concentration (Risk Indicator) 
    #Shows dependency on a few customers.
    #Lower is generally healthier
    customer_revenue = (
    df.groupby("customer_id")["sales"]
      .sum()
      .sort_values(ascending=False)
    )

    top_10_pct_count = int(len(customer_revenue) * 0.10)
    top_10_pct_revenue_share = (
        customer_revenue.head(top_10_pct_count).sum()
        / customer_revenue.sum() * 100
    )
    
    #summary 
    summary = {
    "total_sales_this_year": float(round(total_sales_this_year,2)),
    "this_month_sales": float(round(This_month_sale,2)),
    "Last_month_sales": float(round(last_month_sale,2)),
    "latest_mom_growth_pct": float(round(latest_mom_growth, 2)),
    "aov": float(aov),
    "top_10_pct_revenue_share": float(round(top_10_pct_revenue_share,2))
    }

    summary_df = pd.DataFrame([summary])
    summary_df.to_csv(
    r"/opt/airflow/data/sales_summary.csv",
    index=False)
    print("insights function ended")
    print("EMAIL html content generation")

    html = f"""
    <h3> Monthly Sales Summary</h3>
    <ul>
        <li><b>Total Sales (YTD):</b> ${summary['total_sales_this_year']:,.2f}</li>
        <li><b>Sales This Month:</b> ${summary['this_month_sales']:,.2f}</li>
        <li><b>Sales Last Month:</b> ${summary['Last_month_sales']:,.2f}</li>
        <li><b>MoM Growth %:</b> {summary['latest_mom_growth_pct']:.2f}%</li>
        <li><b>Average Order Value:</b> ${summary['aov']:,.2f}</li>
        <li><b>Top 10% Revenue Share:</b> {summary['top_10_pct_revenue_share']:.2f}%</li>
    </ul>
    <h3>Please find the attached report for details.</h3>
    <h3> Thank you </h3>
    """

    # Push HTML to XCom
    context["ti"].xcom_push(key="email_html", value=html)
