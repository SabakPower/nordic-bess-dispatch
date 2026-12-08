Section 1 : 

Parameters:
    * Price: the unit is EUR/MWh. price_1 - 10 , price_2 - 20 , price_3 - 40, price_4 - 100 EUR/MWh
    * Power: P_max = 1 MW.
    * Energy window: 0.1 ≤ soc_t ≤ 0.95 [MWh].
    * eta: 0.90 is a round trip efficiency / eta_c= eta_d = 0.949
    * Period: 0.25 h.
    * soc_0 = 0.5 MWh

Section 2:

Decision variables:
    * charge_t: unit MW,  0 ≤ charge_t ≤ 1 MW
    * discharge_t: unit MW,  0 ≤ discharge_t ≤ 1 MW
    * soc_t: unit MWh, 0.1 ≤ soc_t ≤ 0.95 MWh

Section 3:

Objective:
    maximize Σ over t = 1…4 of [ price_t × discharge_t× 0.25 − price_t × charge_t× 0.25]
    Unit check: EUR/MWh × MW× h= EUR
Section 4:

Constraints:
    * Start: soc_0 = 0.5 MWh
    * Balance, t = 1: soc_1 = soc_0 + charge_1 × 0.25 × 0.949 − discharge_1 × 0.25 / 0.949
    * Balance, t = 2: soc_2 = soc_1 + charge_2 × 0.25 × 0.949 − discharge_2 × 0.25 / 0.949
    * Balance, t = 3: soc_3 = soc_2 + charge_3 × 0.25 × 0.949 − discharge_3 × 0.25 / 0.949
    * Balance, t = 4: soc_4 = soc_3 + charge_4 × 0.25 × 0.949 − discharge_4 × 0.25 / 0.949
    * End: soc_4 ≥ soc_0
