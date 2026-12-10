# PREDICTION:
    # t1, price 10: charge / 1 MW → soc_1 ≈ 0.74 MWh
    # t2, price 20: charge / 0.897 MW → soc_2 ≈ 0.95 MWh
    # t3, price 40: discharge / 0.711 MW → soc_3 ≈ 0.763 MWh
    # t4, price 100: discharge / 1 MW → soc_4 ≈ 0.5 MWh (must be ≥ 0.5)
    # Revenue ≈ 25.125 EUR

from pulp import *

prob = LpProblem("BESS", LpMaximize)

# Parameters:
periods = [1, 2, 3, 4] # Each 15 minutes
price = {1: 10, 2: 20, 3: 40, 4: 100} # EUR/MWh
P_max = 1 # MW
P_min = 0 # MW
eta_c = 0.949
eta_d = 0.949
soc_0 = 0.5 #MWh 
soc_min = 0.1 #MWh 
soc_max = 0.95 #MWh 
dt = 0.25 #hr

# Decision variables:
charge = prob.add_variable_dict("charge",(periods,),P_min,P_max,LpContinuous)
discharge = prob.add_variable_dict("discharge",(periods,),P_min,P_max,LpContinuous)
soc = prob.add_variable_dict("SoC",(periods,),soc_min,soc_max,LpContinuous)

# Objective: 
prob += lpSum([price[t]*discharge[t]*dt-price[t]*charge[t]*dt for t in periods])

# Balance loop:
for t in periods:
    if t == 1:
        prev = soc_0
    else:
        prev = soc[t-1]
    prob += soc[t]==prev + charge[t] * dt * eta_c - discharge[t] * dt / eta_d   
prob += soc[4] >= soc_0

stats = prob.solve()
print("Status:", stats.status_str)
print("Revenue:", value(prob.objective), "EUR")
for t in periods:
    print(t,value(charge[t]),"MW",value(discharge[t]),"MW",value(soc[t]),"MWh")

#Check lines:
# soc_1 = 0.5 + 1.0 × 0.25 × 0.949 = 0.73725 (solver 0.73725)✓
# soc_2 = 0.73725 + 0.8967334 × 0.25 × 0.949 = 0.949 (solver 0.95)✓
# soc_3 = 0.95 − 0.7082 × 0.25 / 0.949 = 0.7634 (solver 0.7634)✓
# soc_4 = 0.7634 − 1.0 × 0.25 / 0.949 = 0.5 (solver 0.5)✓
# Window = window: all soc between 0.1 and 0.95 ✓
# end: soc_4 ≥ soc_0 ✓ 
#revenue = −10 × 1.0 × 0.25 − 20 × 0.8967 × 0.25 + 40 × 0.7082 × 0.25 + 100 × 1.0 × 0.25 = 25.0985 (solver 25.098) ✓
