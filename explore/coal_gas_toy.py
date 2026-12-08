from pulp import *
prob = LpProblem("coal_gas_dispatch", LpMinimize)

Demand = 80 #MW
Period = 1 #hr
Price_coal = 30 #EUR/MWh
Power_coal = 40 #MW
Price_gas = 50 #EUR/MWh
Power_gas = 60 #MW

coal = prob.add_variable("coal", 0, Power_coal)
gas = prob.add_variable("gas", 0, Power_gas ,)

# Objective
prob += Price_coal * coal * Period + Price_gas * gas * Period  # 3200

# Constraints
prob += coal + gas == Demand

stats = prob.solve()
print("Cost:", value(prob.objective),"EUR")
print("Status:", stats.status_str)

for v in prob.variables():
    print(v.name, "=", v.varValue, "MW") # coal = 40.0 
                                   # gas = 40.0