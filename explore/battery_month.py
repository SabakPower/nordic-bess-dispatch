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
    
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3&start=2026-10-01&end=2026-10-31",timeout=30)
    if response.status_code != 200:
        sys.exit(f"The response status code is {response.status_code} not 200")
    data = response.json()
    df = pd.DataFrame(data)

    df["t_utc"] = pd.to_datetime(df["unix_seconds"], unit = "s", utc = True)
    df["t_stockholm"] = df["t_utc"].dt.tz_convert("Europe/Stockholm")
    df = df.set_index("t_stockholm")

    rows = len(df)
    print("Total number of rows:",rows)

    P_min = 0 # MW
    P_max = 1 # MW
    eta_c = 0.949 # one way efficiency without any unit
    eta_d = 0.949 # one way efficiency without any unit
    soc_0 = 0.5 # MWh
    soc_min = 0.1 # MWh
    soc_max = 0.95 # MWh
    dt = 0.25 # hr
    tol = 1e-6 # MW 
    month_total = 0
    tol_eur = 0.01 # EUR
    ref_20oct = 143.57 # EUR

    for d, day_df in df.groupby(df.index.date):
        periods = range(1,len(day_df) + 1)
        price = dict(zip(periods,day_df["price"]))

        start = pd.Timestamp(d, tz="Europe/Stockholm")
        end = pd.Timestamp(d + timedelta(days=1), tz="Europe/Stockholm")
        duration = end - start
        expected_rows = duration.total_seconds() / 3600 * 4


        if len(day_df) !=expected_rows:
             sys.exit(f"FAIL: Expected {expected_rows}, received {len(day_df)}")

        prob = LpProblem(f"BESS_SE3_{d}",LpMaximize)

        charge = prob.add_variable_dict("charge",(periods,),P_min,P_max,LpContinuous)
        discharge = prob.add_variable_dict("discharge",(periods,),P_min,P_max,LpContinuous)
        soc = prob.add_variable_dict("Soc",(periods,),soc_min,soc_max,LpContinuous)

        prob += lpSum([price[t]*discharge[t]*dt-price[t]*charge[t]*dt for t in periods])

        for t in periods:
            if t == 1:
                prev = soc_0
            else:
                prev = soc[t-1]
            prob += soc[t] == prev + charge[t] * dt * eta_c - discharge[t] * dt / eta_d
        prob += soc[periods[-1]] >= soc_0

        stats = prob.solve(COIN_CMD(msg=False))

        charge_periods = 0
        discharge_periods = 0
        for t in periods:
            if value(charge[t]) > tol:
                charge_periods = charge_periods +1
            if value(discharge[t]) > tol:
                discharge_periods = discharge_periods + 1

        print(f"{d} | periods: {len(periods)} | {stats.status_str} | revenue: {value(prob.objective):.2f} EUR | charge: {charge_periods} | discharge: {discharge_periods}")

        month_total += value(prob.objective)

        if str(d) == "2026-10-20":
            revenue = value(prob.objective)
            if abs(revenue - ref_20oct) <= tol_eur:
                print("20 October check: PASS")
            else:
                print(f"20 October check: Fail {revenue} vs {ref_20oct}")

    
    print(f"\nTotal revenue: {month_total:.2f} EUR | Average per day: {month_total / 31:.2f} EUR")

main()



