# Input:
# API URL for electricity prices in SE3:
# https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-19
# Start date: 2026-10-19
# End date: 2026-10-19

# Output:
# A Pandas DataFrame containing the full API response
# Print all available dictionary keys
# Print the DataFrame shape (rows, columns)
# Print the first 5 rows of the DataFrame   

# Rule:
# GET request -> API response
# API response -> JSON dictionary using r.json()
# Print all dictionary keys using data.keys()
# Convert the entire dictionary into a DataFrame using pd.DataFrame(data)
# Each dictionary key becomes a column in the DataFrame
# Dictionary values become the rows
# Print df.shape to see the number of rows and columns
# Print df.head() to display the first 5 rows

# Data information:
# unix_seconds: Integer (Unix timestamp in seconds)
# price: Float (electricity price)
# Unit: EUR / MWh
# First timestamp: 1792360800
# Stockholm time: 2026-10-19 00:00
# UTC: 2026-10-18 22:00
# T1 - T0 = 900 seconds = 15 minutes
# Each price represents a 15-minute delivery period

# Date rules:
# The end date is inclusive, so the same start and end date returns the full day
# Dates are interpreted in local time (Europe/Stockholm)

# Edge cases:
# ConnectionError: No internet connection or the API cannot be reached
# Unexpected number of rows: The API request succeeds but returns an unexpected number of rows
# Check the row count against the expected number of 15-minute delivery periods:
# Normal day: 96 rows for 15 minute MTU
# 23-hour day (DST): 92 rows
# 25-hour day (DST): 100 rows 
# Wrong date or unexpected API response: The returned data may contain empty lists or an unexpected number of rows.

# Expected output:
# First: Print all available dictionary keys
# Second: Print the DataFrame shape (rows, columns)
# Third: Print the first all rows using df.head()
# The first timestamp should be 1792360800
# The corresponding first price should be 117.65
# The exact DataFrame shape depends on the number of keys returned by the API
#expected_rows = 96
#rows = <the row count, already inside something you print>
#if rows is not equal to expected_rows:
# print a warning that includes the actual row count

import requests
import pandas as pd
def main():
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3&start=2026-10-19&end=2026-10-19")
    data = response.json()

    print(data.keys())

    df = pd.DataFrame(data)

    print(df.shape)
    print(df.head())
    # prints last 5 intervals 91 -95. 2026-10-19 23:45 to 00:00 Stockholm time. - interval 95 calculation - 1792360800 + (900 * 95) = 1792446300 
    print(df.tail())

    expected_rows = 96
    if len(df) != expected_rows:
        print(f"Warning: Expected {expected_rows} rows, but received {len(df)}.")

main()