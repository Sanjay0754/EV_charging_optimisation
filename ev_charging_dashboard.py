import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pulp

# -------------------------------
# Sidebar Inputs
# -------------------------------
st.title("⚡ EV Charging Optimization Simulator")
st.write("Compare Naïve vs Optimized charging strategies for Electric Vehicles.")

uploaded_file = st.file_uploader("Upload EV Dataset (CSV)", type="csv")

st.sidebar.header("Grid & Tariff Settings")
grid_limit = st.sidebar.number_input("Grid Capacity Limit (kW)", 5, 100, 15)
peak_tariff = st.sidebar.number_input("Peak Tariff (Rs/kWh)", 1, 20, 5)
offpeak_tariff = st.sidebar.number_input("Off-Peak Tariff (Rs/kWh)", 1, 20, 2)

# -------------------------------
# Load Default Data if No Upload
# -------------------------------
if uploaded_file is not None:
    ev_data = pd.read_csv(uploaded_file)
else:
    st.info("No file uploaded. Using demo EV dataset.")
    ev_data = pd.DataFrame([
        {"EV_ID": 1, "Battery_Capacity": 60, "Initial_SOC": 30, "Target_SOC": 90,
         "Arrival": 18, "Departure": 7 + 24, "Max_Power": 7.2},
        {"EV_ID": 2, "Battery_Capacity": 40, "Initial_SOC": 50, "Target_SOC": 100,
         "Arrival": 19, "Departure": 6 + 24, "Max_Power": 11},
        {"EV_ID": 3, "Battery_Capacity": 75, "Initial_SOC": 20, "Target_SOC": 80,
         "Arrival": 20, "Departure": 6 + 24, "Max_Power": 22}
    ])

st.subheader("📋 EV Dataset")
st.dataframe(ev_data)

# -------------------------------
# Time Slots & Tariff
# -------------------------------
time_slots = list(range(18, 31))  # 18:00 to 06:00
tariff = {t: (peak_tariff if 18 <= t < 22 else offpeak_tariff) for t in time_slots}

# -------------------------------
# Naïve Charging
# -------------------------------
def naive_charging(ev_data):
    schedule = pd.DataFrame(0, index=time_slots, columns=ev_data.EV_ID)
    for _, ev in ev_data.iterrows():
        required_energy = (ev.Target_SOC - ev.Initial_SOC) / 100 * ev.Battery_Capacity
        remaining_energy = required_energy
        for t in time_slots:
            if ev.Arrival <= t < ev.Departure and remaining_energy > 0:
                charge = min(ev.Max_Power, remaining_energy)
                schedule.at[t, ev.EV_ID] = charge
                remaining_energy -= charge
    schedule["Total_Load"] = schedule.sum(axis=1)
    cost = sum(schedule["Total_Load"][t] * tariff[t] for t in time_slots)
    peak = schedule["Total_Load"].max()
    return schedule, cost, peak

# -------------------------------
# Optimized Charging (LP)
# -------------------------------
def optimized_charging(ev_data, grid_limit):
    model = pulp.LpProblem("EV_Charging_Optimization", pulp.LpMinimize)
    power = pulp.LpVariable.dicts("P", (ev_data.EV_ID, time_slots), lowBound=0)

    # Objective
    model += pulp.lpSum([power[e][t] * tariff[t] for e in ev_data.EV_ID for t in time_slots])

    # EV constraints
    for _, ev in ev_data.iterrows():
        required_energy = (ev.Target_SOC - ev.Initial_SOC) / 100 * ev.Battery_Capacity
        model += pulp.lpSum([power[ev.EV_ID][t] for t in time_slots
                             if ev.Arrival <= t < ev.Departure]) >= required_energy
        for t in time_slots:
            model += power[ev.EV_ID][t] <= (ev.Max_Power if ev.Arrival <= t < ev.Departure else 0)

    # Grid constraint
    for t in time_slots:
        model += pulp.lpSum([power[e][t] for e in ev_data.EV_ID]) <= grid_limit

    model.solve()

    schedule = pd.DataFrame(0, index=time_slots, columns=ev_data.EV_ID)
    for e in ev_data.EV_ID:
        for t in time_slots:
            schedule.at[t, e] = pulp.value(power[e][t])

    schedule["Total_Load"] = schedule.sum(axis=1)
    cost = sum(schedule["Total_Load"][t] * tariff[t] for t in time_slots)
    peak = schedule["Total_Load"].max()
    return schedule, cost, peak

# -------------------------------
# Run Both Strategies
# -------------------------------
naive_schedule, naive_cost, naive_peak = naive_charging(ev_data)
opt_schedule, opt_cost, opt_peak = optimized_charging(ev_data, grid_limit)

# -------------------------------
# Results
# -------------------------------
st.subheader("🔌 Charging Strategy Comparison")

col1, col2 = st.columns(2)
with col1:
    st.metric("Naïve Cost", f"₹{naive_cost:.2f}")
    st.metric("Naïve Peak Load", f"{naive_peak:.2f} kW")
with col2:
    st.metric("Optimized Cost", f"₹{opt_cost:.2f}")
    st.metric("Optimized Peak Load", f"{opt_peak:.2f} kW")

st.success(f"💰 Savings: ₹{naive_cost - opt_cost:.2f}, ⚡ Peak Reduction: {naive_peak - opt_peak:.2f} kW")

# -------------------------------
# Plot Results
# -------------------------------
fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

# Naïve
axes[0].set_title("Naïve Charging")
for e in ev_data.EV_ID:
    axes[0].plot(naive_schedule.index, naive_schedule[e], marker="o", label=f"EV {e}")
axes[0].plot(naive_schedule.index, naive_schedule["Total_Load"], "k--", linewidth=2, label="Total Load")
axes[0].axhline(grid_limit, color="r", linestyle="--", label="Grid Limit")
axes[0].set_ylabel("Power (kW)")
axes[0].legend()

# Optimized
axes[1].set_title("Optimized Charging")
for e in ev_data.EV_ID:
    axes[1].plot(opt_schedule.index, opt_schedule[e], marker="o", label=f"EV {e}")
axes[1].plot(opt_schedule.index, opt_schedule["Total_Load"], "k--", linewidth=2, label="Total Load")
axes[1].axhline(grid_limit, color="r", linestyle="--", label="Grid Limit")
axes[1].set_xlabel("Time (Hour)")
axes[1].set_ylabel("Power (kW)")
axes[1].legend()

st.pyplot(fig)

# -------------------------------
# Download Options
# -------------------------------
st.subheader("⬇ Download Results")
naive_csv = naive_schedule.to_csv().encode("utf-8")
opt_csv = opt_schedule.to_csv().encode("utf-8")

st.download_button("Download Naïve Schedule CSV", naive_csv, "naive_schedule.csv", "text/csv")
st.download_button("Download Optimized Schedule CSV", opt_csv, "optimized_schedule.csv", "text/csv")
