# Monthly Sales Report Automation with Apache Airflow
---
This project demonstrates an end-to-end **data analytics automation pipeline** built using **Apache Airflow**.  

The pipeline ingests a raw sales CSV file, performs data cleaning and transformation, computes key business KPIs, generates a monthly summary report, and automatically emails the insights with an attached CSV report.

---
### How to Run the Project (Local Setup)

This project runs locally using **Dockerized Apache Airflow** and sends the monthly sales report via email. Follow the steps below to get it running end-to-end.

Prerequisites - Docker.

- Clone the Repository
- Change below values in docker compose file with your email and app password, also email in task4 in Monthly_sales_report.py.

```yaml
AIRFLOW__SMTP__SMTP_USER: your_email@gmail.com
AIRFLOW__SMTP__SMTP_PASSWORD: your_app_password
AIRFLOW__SMTP__SMTP_MAIL_FROM: your_email@gmail.com
```

Then run following command
```
docker compose up
```
Access Airflow UI at: http://localhost:8080

---
## Project Overview

**Goal:**  
Automate monthly sales reporting so stakeholders receive consistent, timely, and actionable insights without manual effort.

**Pipeline Flow:**

Raw CSV → Data Cleaning / transformations ->  KPI Analysis and Summary Report → Email Delivery

---

## Tech Stack

- **Apache Airflow** – workflow orchestration & scheduling  
- **Python** – data processing and analysis  
- **Pandas** – data cleaning, aggregation, KPI computation  
- **Docker & Docker Compose** – local Airflow environment  
- **EmailOperator (SMTP)** – automated report delivery  

---

## DAG Details

**DAG Name:** `Monthly_sales_report`  
**Schedule:** `@monthly`  
**Start Date:** `2026-01-01`

### Tasks Breakdown

### 1. File Validation (`check_file`)
- Uses `BashOperator` to validate file integrity with `shasum`
- Ensures the input file exists before downstream processing

### 2. Data Cleaning (`Cleaning_stage`)
- Reads raw `orders.csv`
- Removes duplicate orders (by `id`)
- Converts `order_date` into:
  - `year`
  - `month`
  - `quarter`
- Cleans text fields (`ship_mode`)
- Casts `sales` to numeric
- Outputs cleaned data to `cleaned_orders.csv`

### 3. Insights Generation (`Insights_stage`)
Computes key business metrics for the **current year (2017)**:

- **Total Sales (YTD)**
- **Sales This Month**
- **Sales Last Month**
- **Month-over-Month (MoM) Growth %**
- **Average Order Value (AOV)**
- **Top 10% Customer Revenue Share** (concentration risk)

Outputs:
- `sales_summary.csv`
- HTML summary pushed via **XCom** for email rendering

### 4. Email Delivery (`send_email`)
- Sends a formatted HTML email
- Attaches `sales_summary.csv`
- Pulls email body from XCom

---

## Project Structure

```text
.
├── dags/
│   ├── Monthly_sales_report.py      # Airflow DAG definition
│   ├── pre_process.py               # Data cleaning/Tranformation logic
│   ├── Insights_sales.py             # KPI computation + email HTML
├── data/
│   ├── orders.csv                   # Raw input data
│   ├── cleaned_orders.csv           # Cleaned dataset
│   ├── sales_summary.csv             # KPI summary output
├── docker-compose.yaml              # Airflow + Postgres setup
├── .env                             # AIRFLOW_UID configuration
└── README.md
