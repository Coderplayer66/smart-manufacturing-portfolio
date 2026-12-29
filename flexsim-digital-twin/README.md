# Folding Frame & Fabric Production Line Digital Twin (FlexSim)

Structured workstation configuration parameters, stochastic processing-time distributions, tier investment schedules, and 14-hour shift (`08:00–22:00`, `50,400 s`) simulation outcomes exported from the FlexSim 3D digital twin.

## Files

- `station_parameters_and_utilization.csv` — Machine-level stochastic cycle-time distributions, Level 1/2/3 fixed cost tiers, selected configuration tier, and verified active utilization share across all 7 processing stations (`Tube Cutting`, `Welding`, `Painting`, `Fabric Cutting`, `Sewing`, `Pre-Assembly`, `Final Assembly`).
- `simulation_results_summary.json` — Complete shift summary including dual-ASRS kinematics (`2` cranes, `v_max = 4.0 m/s`, `a = 3.0 m/s²`), buffer capacities (`50` global, `100` rack-front staging), source blocking verification (`100.0%` productive across `Source1..3`), and financial reconciliation (`Gross Revenue 113,400`, `Fixed Cost -13,710`, `Variable Cost -29,748`, `Net Profit +69,942`, `61.68%` net margin).
