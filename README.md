# ⚡ EV Charging Optimization Simulator

EV Charging Optimization Simulator is a Python-based interactive web application built with **Streamlit** that allows users to simulate and compare **naïve vs optimized EV charging strategies**.  
The tool provides insights into charging costs, grid peak loads, and optimized scheduling for energy-efficient EV fleet management.  

---

## 🚀 Features

- 📂 **Upload Your EV Dataset** (CSV format) or use the built-in demo dataset  
- 🔋 **Charging Strategies**:  
  - **Naïve** – Immediate charging until target SOC  
  - **Optimized** – LP-based cost minimization while respecting grid constraints  
- ⚙️ **Custom Grid & Tariff Settings** (capacity limits, peak/off-peak tariffs)  
- 📊 **Visualization**: Charging profiles, total load, and grid limits plotted for comparison  
- ⬇️ **Export**: Download charging schedules as CSV files for further analysis  

---

## 🛠️ Technologies Used

- [Python 3]
- [Streamlit] – Interactive web UI  
- [Pandas] & [NumPy] – Data handling & computations  
- [Matplotlib] – Visualization  
- [PuLP] – Linear programming solver
