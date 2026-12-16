# Date: 2026-10-20, because it has a price spread of 143.21 EUR/MWh 96 periods
# Prices: dict, keyed by period number 1–96. 96 entries
# Periods: 
    # list, values 1 to 96. Decision variables: 3 × 96 = 288 (charge, discharge, soc)
    # Constraints: 96 balance + 1 end = 97 
    # End line: prob += soc[periods[-1]] >= soc_0
# Unchanged parameters: 
    # P_max = 1 MW, P_min = 0 MW, eta_c = eta_d = 0.949, 
    # soc_min = 0.1 MWh, soc_max = 0.95 MWh, soc_0 = 0.5 MWh, dt = 0.25 h
# Prediction: 
    # 0.85 / 0.237 = 3.59, so 4 charge periods per cycle (3 at full power, the last partial)
    # Two cycles, charging in the valleys and discharging into the morning and evening peaks
    # About 8 charge periods

import sys
import requests
import pandas as pd
from pulp import *

def load_prices():
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3&start=2026-10-20&end=2026-10-20")
   
    data = response.json()
    print("Unit:",data["unit"])

    df = pd.DataFrame(data)
    df["t_utc"] = pd.to_datetime(df["unix_seconds"], unit="s", utc=True)
    df["t_stockholm"] = df["t_utc"].dt.tz_convert("Europe/Stockholm")

    df = df.set_index("t_stockholm")
    expected_rows = 96
    if len(df) != expected_rows:
        sys.exit(f"Expected {expected_rows} rows, but received {len(df)}")
    df = df.drop(columns = ["license_info", "deprecated","unit"])

    periods = range(1, len(df) + 1)
    price = dict(zip(periods,df["price"]))
    print("Interval 1:", price[1], "EUR/MWh", df.index[0])
    print("Interval 96:",price[96], "EUR/MWh", df.index[-1])
    return price


def main():
    price = load_prices()
    periods = list(price.keys())
    print("First period:",periods[0],"\nLast period:",periods[-1])
    print("Periods in price:", len(price))
    

    prob = LpProblem("BESS_dispatch_SE3_One_day", LpMaximize)
    
    P_min = 0 # MW
    P_max = 1 # MW
    eta_c = 0.949 # one way efficiency without any unit
    eta_d = 0.949 # one way efficiency without any unit
    soc_0 = 0.5 # MWh
    soc_min = 0.1 # MWh
    soc_max = 0.95 # MWh
    dt = 0.25 # hr

    charge = prob.add_variable_dict("charge",(periods,),P_min,P_max,LpContinuous)
    discharge = prob.add_variable_dict("discharge",(periods,),P_min,P_max,LpContinuous)
    soc = prob.add_variable_dict("Soc",(periods,),soc_min,soc_max,LpContinuous)

    prob += lpSum([price[t]*discharge[t]*dt-price[t]*charge[t]*dt for t in periods])

    for t in periods:
        if t == 1:
            prev = soc_0
        else:
            prev = soc[t-1]
        prob += soc[t]== prev + charge[t] * dt * eta_c - discharge[t] * dt / eta_d
    prob += soc[periods[-1]] >=soc_0

    stats = prob.solve()
    for t in [1,17,96]:
        money = price[t] * value(discharge[t]) * dt - price[t] *value(charge[t]) * dt
        print("t",t,":", money, "EUR")

    print("Status:", stats.status_str)
    print("Revenue:", value(prob.objective), "EUR") # Prediction: range 80 - 160 EUR

    for t in periods:
        print(t, value(charge[t]),"MW",value(discharge[t]),"MW",value(soc[t]), "MWh")

    tol = 1e-6 # MW or MWh 
    charge_periods = 0
    discharge_periods = 0
    for t in periods:
        if value(charge[t]) > tol:
            charge_periods = charge_periods +1
        if value(discharge[t]) > tol:
            discharge_periods = discharge_periods + 1
    print("\nChecks:")
    print("Charge periods:", charge_periods)
    print("Discharge periods:", discharge_periods)

    soc_values = []
    for t in periods:
        soc_values.append(value(soc[t]))
    print("Minimum SoC:", min(soc_values), "MWh")
    print("Maximum SoC:", max(soc_values), "MWh")

    if min(soc_values) >= soc_min - tol and max(soc_values) <= soc_max + tol:
        print("SoC window check: PASS")
    else:
        print("SoC window check: FAIL")

    if soc_values[-1] >= soc_0 -tol:
        print("Final SoC check: PASS")
    else:
        print("Final SoC check: FAIL")


main()

# t1: 0.5 MWh − 0.5184 MW × 0.25 h / 0.949 = 0.3634 MWh (solver 0.36343519) ✓ | grid 0.1296 MWh × 98.83 EUR/MWh = +12.81 EUR ✓
# t17: 0.1 MWh + 1 MW × 0.25 h × 0.949 = 0.33725 MWh (solver 0.33725) ✓ | grid 0.25 MWh × 85.0 EUR/MWh = −21.25 EUR ✓
# t96: 0.26275 MWh + 1 MW × 0.25 h × 0.949 = 0.5 MWh (solver 0.5) ✓ | grid 0.25 MWh × 41.92 EUR/MWh = −10.48 EUR ✓