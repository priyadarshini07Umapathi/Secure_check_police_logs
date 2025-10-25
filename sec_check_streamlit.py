import streamlit as st
import pandas as pd
from pymysql import Connect
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
import altair as alt
def create_connection():
    try:
        db_user = 'root'
        db_password = 'pachu'
        db_host = 'localhost'
        db_name = 'db2'
        engine = create_engine(f'mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}')
        with engine.connect() as connection:
            print("Successfully connected to the database!")
        return connection
    except Exception as e:
      print(f"Database connection error:{e}")
      return None
#create_connection()
def fetch_data(query):
      try:
          db_user = 'root'
          db_password = 'pachu'
          db_host = 'localhost'
          db_name = 'db2'
          engine = create_engine(f'mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}')
          conn=engine.connect()
          sql_query=pd.read_sql_query(query,conn)
          df=pd.DataFrame(sql_query)
         # print(df)
          return df
      except Exception as e:
       print(f"Database connection error:{e}")
       return None
#fetch_data(query="select * from police1")
st.set_page_config(page_title="SecureCheck: A Python-SQL Digital Ledger for Police Post Logs", layout="wide")
st.markdown("<h1 style='text-align: center;',style='color: Black;',backgroundcolor=>SecureCheck: A Python-SQL Digital Ledger for Police Post Logs</h1>", unsafe_allow_html=True)
st.header("	👮Police Logs Table👮")
sql_query1="Select * from police1"
data=fetch_data(sql_query1)
st.dataframe(data)
st.header("📊Some Key Metrics📊")
col1, col2,col3 = st.columns(3)
with col1:
    total_records= data.shape[0]
    st.metric("No of Records",total_records)
with col2:
    tickets=data[data['stop_outcome'].str.contains("ticket",case=False,na=False)].shape[0]
    st.metric("No of Tickets",tickets)
with col3:
    drug=data[data['drugs_related_stop']==1].shape[0]
    st.metric("No of Drug related stops",drug)
col4, col5, col6 = st.columns(3)
with col4:
    warn=data[data['stop_outcome'].str.contains("warning",case=False,na=False)].shape[0]
    st.metric("No of Warnings",warn)
with col5:
    arrest=data[data['stop_outcome'].str.contains("arrest",case=False,na=False)].shape[0]
    st.metric("No of Arrests",arrest)
  
st.header("📊Bar Chart Visualization of Metrics📊")
data_dict = {
        "Total_Records": total_records,
        "Drug_Related_stops": drug,
        "No_of_tickets": tickets,
        "No_of_warnings": warn,
        "No_of_arrests": arrest
    }

df_chart = pd.DataFrame(list(data_dict.items()), columns=["Category", "Value"])

chart = alt.Chart(df_chart).mark_bar().encode(
        x='Category',
        y='Value'
    )
st.altair_chart(chart, use_container_width=True)


st.header("🔍Query Insights🔎")
selected_query=st.selectbox("Select a query to run",[
    "The top 10 vehicle_Number involved in drug-related stops",
    "Vehicles which are most frequently searched",
    "Highest arrest rate with driver age group",
    "The gender distribution of drivers stopped in each country",
    "The highest search rate of race and gender combination",
    "The time of day sees the most traffic stops",
    "The average stop duration for different violations",
    "Are stops during the night more likely to lead to arrests",
    "Violations which are most associated with searches or arrests",
    "The violations which are most common among younger drivers (<25)",
    "Is there a violation that rarely results in search or arrest",
    "Countries report the highest rate of drug-related stops",
    "Arrest rate by country and violation",
    "Country has the most stops with search conducted",
    "Yearly Breakdown of Stops and Arrests by Country",
    "Driver Violation Trends Based on Age and Race",
    "Time Period Analysis of Stops ",
    "Violations with High Search and Arrest Rates",
    "Driver Demographics by Country",
    "Top 5 Violations with Highest Arrest Rates" ])    
query_mapping={
    "The top 10 vehicle_Number involved in drug-related stops": 
    "SELECT vehicle_number FROM police1 where drugs_related_stop='TRUE' ORDER BY drugs_related_stop DESC LIMIT 10",

    "Vehicles which are most frequently searched":
    "select vehicle_number, count(vehicle_number) as frequency from police1 where search_conducted ='TRUE' and search_type='Vehicle Search' group by vehicle_number ORDER BY frequency DESC limit 10",

    "Highest arrest rate with driver age group":
    "SELECT driver_age, AVG(is_arrested='TRUE') AS arrest_rate FROM police1 GROUP BY driver_age ORDER BY arrest_rate DESC",

    "The gender distribution of drivers stopped in each country":
    "SELECT country_name, driver_gender,COUNT(*) AS count FROM police1 GROUP BY country_name,driver_gender ORDER BY country_name",

    "The highest search rate of race and gender combination":
    "SELECT driver_race, driver_gender, AVG(search_conducted='TRUE') AS search_rate FROM police1 GROUP BY driver_race, driver_gender ORDER BY search_rate DESC LIMIT 1",

    "The time of day sees the most traffic stops":
    "select stop_time, count(stop_time) as No_of_times from police1 where hour(stop_time)>=6 or hour(stop_time)< 18 group by stop_time order by No_of_times desc limit 1",

    "The average stop duration for different violations":
    "select avg(stop_duration) as Avg_duration, violation from police1 group by violation order by Avg_duration desc",

    "Are stops during the night more likely to lead to arrests":
    "select AVG(is_arrested='TRUE') AS night_arrest_rate from police1 where hour(stop_time)>=18 or hour(stop_time)<6 and is_arrested='TRUE'",

    "Violations which are most associated with searches or arrests":
    "SELECT violation, AVG(search_conducted='TRUE') AS search_rate, AVG(is_arrested='TRUE') AS arrest_rate,count(search_conducted) as Searches,count(is_arrested) as Arrest FROM police1 GROUP BY violation ORDER BY search_rate DESC, arrest_rate DESC",

    "The violations which are most common among younger drivers (<25)":
    "select violation, count(violation) as Count from police1 where driver_age < 25 group by violation order by Count desc",

    "Is there a violation that rarely results in search or arrest":
    "SELECT violation, AVG(search_conducted='TRUE') AS search_rate, AVG(is_arrested='TRUE') AS arrest_rate FROM police1 GROUP BY violation having search_rate<0.5 and arrest_rate<0.5",

    "Countries report the highest rate of drug-related stops":
    "select country_name, avg(drugs_related_stop='True') as Average from police1 group by country_name order by Average desc",

    "Arrest rate by country and violation":
    "select country_name, violation,avg(is_arrested='True') as arrest_rate from police1 where stop_outcome='Arrest' group by country_name, violation order by arrest_rate desc",

    "Country has the most stops with search conducted":
    "select country_name, count(country_name) as No_of_times from police1 where search_conducted='TRUE' group by country_name order by No_of_times desc",

    "Yearly Breakdown of Stops and Arrests by Country":
    "SELECT	country_name,year(stop_date) as Year,count(stop_outcome) AS Total,avg(is_arrested='True') as Arrest_rate FROM police1 where stop_outcome='Arrest' and is_arrested='TRUE' group by country_name,year(stop_date) order by country_name desc",

    "Driver Violation Trends Based on Age and Race":
    "SELECT driver_age, driver_race, violation, COUNT(*) AS count FROM police1 GROUP BY driver_age, driver_race, violation ORDER BY count DESC",

    "Time Period Analysis of Stops ":
    "SELECT YEAR(stop_date) AS year, MONTH(stop_date) AS month, HOUR(stop_time) AS hour, COUNT(*) AS stops FROM police1 GROUP BY year, month, hour ORDER BY year, month, hour",

    "Violations with High Search and Arrest Rates":
    "select violation, avg(search_conducted='TRUE') as search_rate, avg(is_arrested='True') as Arrest_rate from police1 group by violation order by search_rate desc, Arrest_rate desc",

    "Driver Demographics by Country":
    "select country_name, avg(driver_race='Asian') as Asian, avg(driver_race='Black') as Black,avg(driver_race='Hispanic') as Hispanic,avg(driver_race='Other') as Other,avg(driver_race='White') as White from police1 group by country_name",

    "Top 5 Violations with Highest Arrest Rates":
    "SELECT violation, AVG(is_arrested='TRUE') AS arrest_rate FROM police1 GROUP BY violation ORDER BY arrest_rate DESC LIMIT 5"}

if st.button("Run Query"):
   data_tab=fetch_data(query_mapping[selected_query])
   if data_tab is not None and not data_tab.empty:
    st.write(data_tab)
   else:
       st.warning("No Records Found")
st.markdown("Fill the form to know about prediction based on existing data")


with st.form("Police Logs Form"):
    
  stop_date = st.date_input("Stop Date")
  stop_time = st.time_input("Stop Time")
  country_name = st.text_input("Country Name")
  driver_gender = st.selectbox("Driver Gender", ["Male", "Female"])
  driver_age_raw = st.text_input("Driver Age (Raw)")
  driver_age = st.number_input("Driver Age", min_value=16, max_value=100, value=27)
  driver_race = st.selectbox("Driver Race", data['driver_race'].dropna().unique())
  violation = st.text_input("Violation")
  search_conducted = st.selectbox("Was a Search Conducted?", ["0", "1"])
  search_type = st.text_input("Search Type")
  stop_outcome_input = st.text_input("Stop Outcome (Optional)")
  is_arrested = st.selectbox("Was Driver Arrested?", ["0", "1"])
  stop_duration = st.selectbox("Stop Duration", data['stop_duration'].dropna().unique())
  drugs_related_stop = st.selectbox("Drug Related Stop?", ["0", "1"])
  vehicle_number = st.text_input("Vehicle Number")
  timestamp=pd.Timestamp.now()
  
  submitted = st.form_submit_button("Predict Stop Outcome & Violation")

if submitted:
    filtered_data = data[
        (data['driver_gender'] == driver_gender) &
        (data['driver_age'] == driver_age) &
        (data['search_conducted'] == search_conducted) &
        (data['stop_duration'] == stop_duration)
    ]
    
    if not filtered_data.empty:
        predicted_outcome = filtered_data['stop_outcome'].mode()[0]
        predicted_violation = filtered_data['violation'].mode()[0]
    else:
        predicted_outcome = "warning"
        predicted_violation = "speeding"

        search_text= "A search was conducted" if int(search_conducted) else "No search was conducted"
        drug_text="was drug related" if int(drugs_related_stop) else "was not drug related"


    st.markdown(f"""
    **Prediction Summary**
    - **Predicted Violation:** {predicted_violation}
    - **Predicted Stop Outcome:** {predicted_outcome}

    
    
    📒A {driver_age}-year-old {driver_gender} driver was stopped  for {violation} at {stop_time.strftime("%H:%M:%S")}. 
    {search_text}, and he received a {predicted_outcome}. 
    The stop lasted {stop_duration} and {drug_text}.
    """)    




