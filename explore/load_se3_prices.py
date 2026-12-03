#Import requests and pandas using pd as pandas alias
#Send a GET request to the SE3 Price API URL: https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-25 and save the response in variable "response"
#JSON from API convert the response into python dictionary called "data"
#Then convert the "data" into a DataFrame called "df"
#show the time in utc, convert utc to stockholm time, drop the three columns (license_info, deprecated,unit), put stockholm time in index and print first and last time value
#Group by the date of the index and results  we printed
#output: print rows per day, since it's DST one day has 100 intervals, print price in EUR/MWh max and min per day and calculate the spread
    # DataFrame shape, first and last 5 rows, 
#validate with number of rows, check if DataFrame has 676 rows, if not print a number of actual rows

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
    expected_rows = 676
    if len(df) != expected_rows:
        print(f"Warning: Expected {expected_rows} rows, but received {len(df)}.")
    row_per_day = df.groupby(df.index.date).size()
    daily_min = df.groupby(df.index.date)["price"].min()
    daily_max = df.groupby(df.index.date)["price"].max()
    print(row_per_day)
    print(f"\nMax Price:\n{daily_max}\n\nMin Price:\n{daily_min}\n\nSpread:\n{daily_max - daily_min}")

    df = df.drop(columns = ["license_info", "deprecated","unit"])
    
    print(df.index[0])  
    
    print(df.index[-1])  

    print(df.shape) 
    print(df.head())
    print(df.tail())


main()