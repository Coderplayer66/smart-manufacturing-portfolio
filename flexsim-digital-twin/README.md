# Folding Frame & Fabric Production Line 3D DES Model (FlexSim)

Structured workstation configuration parameters, stochastic processing-time distributions, equipment-tier cost schedules, and `50,400 s` (`14-hr dual-shift operating window, 08:00–22:00`) simulation outcomes exported from an offline FlexSim 3D discrete-event simulation (DES) built with a digital-twin-ready telemetry schema.

## Files

- `station_parameters_and_utilization.csv` — Machine-level stochastic cycle-time distributions, Level 1/2/3 tier fixed cost schedules, selected configuration tier, and verified active utilization share across all 7 processing stations (`Tube Cutting`, `Welding`, `Painting`, `Fabric Cutting`, `Sewing`, `Pre-Assembly`, `Final Assembly`).
- `simulation_results_summary.json` — Complete 14-hr dual-shift model ledger including dual-ASRS kinematics (`2` cranes, `v_max = 4.0 m/s`, `a = 3.0 m/s²`), buffer capacities (`50` global, `100` rack-front staging), source blocking verification (`100.0%` productive across `Source1..3`), and direct-cost economic reconciliation in simulation currency units (`Gross Revenue 113,400`, `Machine-Tier Fixed Cost -13,710`, `Variable Material Cost -29,748`, `Simulated Operating Surplus +69,942`, `61.68%` model operating margin — excluding plant overhead, labor payroll, utilities, and ASRS CapEx depreciation).
