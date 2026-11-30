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
# Print the last 5 rows of the DataFrame
# Print a warning if the row count is not 96

# Rule:
# GET request -> API response
# API response -> JSON dictionary using response.json()
# Print all dictionary keys using data.keys()
# Convert the entire dictionary into a DataFrame using pd.DataFrame(data)
# Each dictionary key becomes a column in the DataFrame
# Keys whose values are lists -> each list becomes a column, with one value per row
# Keys whose values are single values -> the value is repeated down the column
# Print df.shape to see the number of rows and columns
# Print df.head() to display the first 5 rows
# Print df.tail() to display the last 5 rows
# Check len(df) against the expected row count and print a warning with the actual count if they differ

# Data information:
# unix_seconds: Integer (Unix timestamp in seconds)
# price: Float (electricity price)
# Unit: EUR / MWh
# First timestamp: 1792360800
# Stockholm time: 2026-10-19 00:00
# UTC: 2026-10-18 22:00
# Last row (row 95) timestamp: 1792446300
# Last row (row 95) Stockholm time: 2026-10-19 23:45
# Last row (row 95) UTC: 2026-10-19 21:45
# T1 - T0 = 900 seconds = 15 minutes
# Each price represents a 15-minute delivery period

# Date rules:
# The end date is inclusive, so the same start and end date returns the full day
# Dates are interpreted in local time (Europe/Stockholm)

# Edge cases:
# ConnectionError: No internet connection or the API cannot be reached
# If the row count is not 96, the script prints a warning showing the actual row count
# Wrong date or unexpected API response: The returned data may contain empty lists or an unexpected number of rows

# Expected output:
# First: Print all available dictionary keys
# Second: Print the DataFrame shape (rows, columns)
# Third: Print the first 5 rows using df.head()
# Fourth: Print the last 5 rows using df.tail()
# Fifth: Print a warning if the row count is not 96
# The first timestamp should be 1792360800
# The corresponding first price should be 117.65
# The exact DataFrame shape depends on the number of keys returned by the API

# Prediction:
# Predicted shape: (96, 2)
# Actual shape: (96, 3)
# I missed the third column because I overlooked the license_info key in the API response.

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