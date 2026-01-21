from airflow import DAG
from datetime import datetime,timedelta
from airflow.operators.bash_operator import BashOperator
from airflow.operators.python_operator import PythonOperator
from airflow.operators.email_operator import EmailOperator

from pre_process import preprocess
from Insights_sales import Insights_and_email

default_args={
"owner":'airflow',
"start_date": datetime(2026,1,1),
'retries': 1,
'retry_delay': timedelta(minutes=5)
}

with DAG(
    dag_id ="Monthly_sales_report",
    default_args = default_args,
    schedule_interval="@monthly",
    description='A simple DAG to fetch orders csv file and send insights email'
) as dag:

    #task 1
    check_file = BashOperator(
        task_id ="check_file",
        bash_command = "shasum /opt/airflow/data/orders.csv",
        retries = 2,
        retry_delay = timedelta(seconds=15)
    )

    #task 2
    pre_process = PythonOperator(
        task_id ="Cleaning_stage",
        python_callable = preprocess
    )

    #task 3 
    Generate_Insights = PythonOperator(
        task_id ="Insights_stage",
        python_callable = Insights_and_email
    )

    #task 4
    email = EmailOperator(
    task_id="send_email",
    to="pramodteepireddy@gmail.com",
    subject="Monthly Sales Summary Report Generated",
    html_content="{{ ti.xcom_pull(task_ids='Insights_stage', key='email_html') }}",
    files=["/opt/airflow/data/sales_summary.csv"]
    )


    check_file >> pre_process >> Generate_Insights >> email