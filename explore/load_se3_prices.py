#Import requests and pandas using pd as pandas alias
#Send a GET request to the SE3 Price API URL: https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-19 and save the response in variable "response"
#JSON from API convert the response into python dictionary called "data"
#Then convert the "data" into a DataFrame called "df"
#show the time in utc, convert utc to stockholm time, drop the two columns (license_info, deprecated), put stockholm time in index and print first and last time value
#output: DataFrame shape, first and last 5 rows
#validate with number of rows, check if DataFrame has 96 rows, if not print a number of actual rows

import requests
import pandas as pd
def main():
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-25")
    data = response.json()
    print("Unit:",data["unit"])

    df = pd.DataFrame(data)
    
    df["t_utc"] = pd.to_datetime(df["unix_seconds"], unit="s", utc=True)
   
    df["t_stockholm"] = df["t_utc"].dt.tz_convert("Europe/Stockholm")
    
    df = df.set_index("t_stockholm")
    row_per_day = df.groupby(df.index.date).size() 
    print(row_per_day) # 2026-10-19    96
                       # 2026-10-20    96
                       # 2026-10-21    96
                       # 2026-10-22    96
                       # 2026-10-23    96
                       # 2026-10-24    96
                       # 2026-10-25    100       
    df = df.drop(columns = ["license_info", "deprecated","unit"])
    
    print(df.index[0])  
    
    print(df.index[-1])  

    print(df.shape) 
    print(df.head())
    print(df.tail())

    expected_rows = 676
    if len(df) != expected_rows:
        print(f"Warning: Expected {expected_rows} rows, but received {len(df)}.")

main()