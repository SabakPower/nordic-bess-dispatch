# Date: start: 2026-10-01 / end: 2026-10-31. 
        # Number of days 31.
        # 96 periods in every day, except October 25 we have 100 periods transition day DST. 
        # Total periods 96 * 30 + 100 = 2,980
# Fetch: One Api call, the Link: https://api.energy-charts.info/price?bzn=SE3&start=2026-10-01&end=2026-10-31 
# Structure: Everything daily goes in the loop: periods and price dict, the row check, the model and the solve, the checks and prints
        # After the loop two lines are printed, month total revenue in EUR and the average EUR per day
# rows = hours in that Stockholm day × 4. That gives 24 h → 96, 25 h → 100 (October) and 23 h → 92 (March)
# Periods and Decision variables:
        # Normal day - values 1 to 96 / 3 * 96 = 288 (charge, discharge, soc)
        # DST day - values 1 to 100  / 3 * 100 = 300 
# Constraints:
        # Normal day - 96 balance + 1 end = 97
        # DST day - 100 balance + 1 end = 101 
# Solver: runs and gives results 31 times
# SoC decision: reset to 0.5 MWh each day, since the end rule SoC >= 0.5 MWh solver keeps battery SoC equal to 0.5 
# Outputs: 
        # Each day prints: date, periods, revenue (EUR), charge periods 
        # For one month: Month total revenue (EUR) and average revenue per day (EUR)
# Check: 20 Oct revenue = 143.57 EUR (battery_day.py), within tol
# Predictions:
        # Revenue (EUR): Weekdays = 2,354 - 3,146 EUR / Saturday = 290 EUR / Sunday = 44 EUR 
            # Month total range = 2,688 - 3,480 EUR / average per day = 86.7 - 112.3 EUR


import requests
import pandas as pd 
from pulp import *
from datetime import timedelta
import sys

def main():
    
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3&start=2026-10-01&end=2026-10-31")
    data = response.json()
    df = pd.DataFrame(data)

    df["t_utc"] = pd.to_datetime(df["unix_seconds"], unit = "s", utc = True)
    df["t_stockholm"] = df["t_utc"].dt.tz_convert("Europe/Stockholm")
    df = df.set_index("t_stockholm")

    rows = len(df)
    row_per_day = df.groupby(df.index.date).size()
    print("Total number of rows:",rows)
    print(row_per_day)

    for d, day_df in df.groupby(df.index.date):
        periods = range(1,len(day_df) + 1)
        price = dict(zip(periods,day_df["price"]))

        start = pd.Timestamp(d, tz="Europe/Stockholm")
        end = pd.Timestamp(d + timedelta(days=1), tz="Europe/Stockholm")
        duration = end - start
        expected_rows = duration.total_seconds() / 3600 * 4

        print(d,len(periods), price[1], price[len(periods)])

        if len(day_df) !=expected_rows:
             sys.exit(f"FAIL: Expected {expected_rows}, received {len(day_df)}")
        else:
            print("Expected row check: Pass")
             
main()




