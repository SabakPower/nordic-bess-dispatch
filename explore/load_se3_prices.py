#Import requests and pandas using pd as pandas alias
#Send a GET request to the SE3 Price API URL: https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-19 and save the response in variable "response"
#JSON from API convert the response into python dictionary called "data"
#Then convert the "data" into a DataFrame called "df"
#output, print the dictionary keys, DataFrame shape, first and last 5 rows
#validate with number of rows, check if DataFrame has 96 rows, if not print a number of actual rows

import requests
import pandas as pd
def main():
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-19")
    data = response.json()

    print(data.keys())

    df = pd.DataFrame(data)

    # shape 96 and 5
    print(df.shape)
    print(df.head())
    # prints last 5 intervals 91 -95. 2026-10-19 23:45 to 00:00 Stockholm time. - interval 95 calculation - 1792360800 + (900 * 95) = 1792446300 
    print(df.tail())

    expected_rows = 96
    if len(df) != expected_rows:
        print(f"Warning: Expected {expected_rows} rows, but received {len(df)}.")

main()