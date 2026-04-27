# NEXUS Logistics Intelligence Brain 🧠

NEXUS is a professional, decision-intelligence control tower designed to transition logistics operations from reactive tracking to proactive management. It combines Machine Learning (XGBoost & Random Forest) with advanced geospatial and financial analytics to provide a comprehensive Command Center for modern logistics fleets.

## 🚀 Key Features

### 1. Network Health Console (Global Analytics)
*   **Geospatial Tracking:** Real-time mapping of active shipments across India, color-coded by SLA risk.
*   **Financial Impact Analysis:** Waterfall charts showing the direct cost of network delays by root cause.
*   **Performance KPIs:** Global monitoring of Network Delay Volatility and SLA Penalty Exposure.

### 2. Risk Command Center (Intelligent Inbox)
*   **Prioritized Action:** An "Intelligence Inbox" that sorts shipments by financial risk and business impact.
*   **Decision Explainability:** Explicit breakdown of *why* a shipment was flagged and the predicted severity.
*   **Automated Workflows:** AI-driven determination of stakeholders to notify (Customer, Shipper, Hub) and whether to auto-resolve or escalate to human managers.

### 3. Hub Stress Analyzer (Infrastructure Intelligence)
*   **Bottleneck Identification:** Ranking of physical warehouses by dwell time and congestion.
*   **Vulnerability Mapping:** Bubble charts showing Hub Centrality vs. Latency to identify systemic risks.

### 4. Lane Efficiency Lab (Route Optimization)
*   **Corridor Benchmarking:** Comparative analysis of the best and worst-performing routes in the country.
*   **Path Discovery:** Data-driven insights to reroute shipments through high-efficiency "Green Lanes."

### 5. Predictive Decision Engine (What-If Simulation)
*   **Interactive Simulation:** Live form to test the AI brain under custom scenarios (Weather, Traffic, Priority).
*   **Live Inference:** Real-time execution of the XGBoost ETA and Random Forest Decision models.

## 🛠️ Technology Stack
*   **Frontend:** Streamlit (Multipage Architecture with custom CSS)
*   **Backend:** Python
*   **Machine Learning:** XGBoost (ETA Regression), Random Forest (Decision Classification)
*   **Data Visualization:** Plotly
*   **Data Processing:** Pandas, NumPy, Scikit-Learn

## 📦 Installation & Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application:**
   ```bash
   streamlit run app.py
   ```

## 📊 Data & Models
The system uses a synthetic dataset of **10,000 trips** with 19+ features (SLA tier, route risk, weather, etc.). Models are pre-trained and stored in the `/models` directory for instant inference.
