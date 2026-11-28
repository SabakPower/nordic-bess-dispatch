# URL: https://api.energy-charts.info/price?bzn=SE3

# Input:  website url for energy chart price in SE3
# Output: The first clearing price in the dataset
#         Type: float
#         Unit: EUR/MWh
# Rule:   get request -> response
#         response -> JSON dictionary
#         dictionary ["price"] -> list of prices
#         List[0] -> the first price cleared (float)
#         print the first price 197.41
#         T1 - T0 = 900/60 = 15 minutes so each price is 15 min delivery time
# Edge cases: if the price key is missing -> keyError
#             if the price key is empty -> IndexError at [0]
#             if there is no internet connection -> ConnectionError
# Function: main() takes no argument
#           It requests the API data and prints one  float
# The prove-it question - why does [0] come after ["price"] and not before it? One line?
# because price retrieves the list from dictionary and 0 the first item from this list

import requests
def main():
    response = requests.get("https://api.energy-charts.info/price?bzn=SE3")
    data = response.json()
    print(data ["price"][0:4])

main()
