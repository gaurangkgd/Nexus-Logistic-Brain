import streamlit as st
import pandas as pd
from modules.model_service import get_model_service
from modules.recommendation_engine import explain_decision

model_service = get_model_service()

st.title("PREDICTIVE DECISION ENGINE")
st.markdown("REAL-TIME ETA UPDATES WITH CONFIDENCE INTERVALS AND RISK SCORING")

with st.form("predictor_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        vehicle_type = st.selectbox("Vehicle Type", ['FTL', 'PTL', 'Reefer', 'Container', 'Light Commercial'])
        weather = st.slider("Weather Severity (0=Clear, 1=Storm)", 0.0, 1.0, 0.2)
        traffic = st.slider("Traffic Level (0=Empty, 1=Gridlock)", 0.0, 1.0, 0.5)
        shipment_priority = st.selectbox("Shipment Priority", ['High', 'Medium', 'Low'])
        customer_priority = st.selectbox("Customer Priority", ['Tier 1 (Enterprise)', 'Tier 2 (Mid-Market)', 'Tier 3 (Standard)'])
        
    with col2:
        route_type = st.selectbox("Route Type", ['National Highway', 'State Highway', 'Expressway'])
        distance_km = st.number_input("Route Distance (km)", value=500.0)
        hub_queue_min = st.number_input("Hub Queue (min)", value=30.0)
        sla_type = st.selectbox("SLA Type", ['Next-Day', 'Standard', 'Express', 'Time-Definite'])
        penalty_exposure = st.number_input("SLA Penalty Exposure (₹)", value=5000.0)
        
    submit = st.form_submit_button("Query Intelligence Engine")

if submit:
    # 1. Run ETA Model
    features_eta = {
        'distance_km': distance_km,
        'vehicle_type': vehicle_type,
        'route_type': route_type,
        'weather_severity': weather,
        'traffic_intensity': traffic,
        'route_risk': 0.5, # Default for live sim
        'hub_queue_min': hub_queue_min,
        'dwell_time_hrs': hub_queue_min / 60.0 + 0.5,
        'driver_behavior_score': 0.8,
        'vehicle_health_score': 0.9
    }
    
    with st.spinner("Running ETA Intelligence..."):
        predicted_actual_eta = model_service.predict_eta(features_eta)
        ideal_eta = distance_km / 50.0
        delay_hrs = max(0, predicted_actual_eta - ideal_eta)
        
        # Infer root cause for the decision engine
        factors = {'Severe Weather': weather, 'Traffic Congestion': traffic, 'Hub Bottleneck': hub_queue_min/300.0}
        root_cause = max(factors, key=factors.get) if max(factors.values()) > 0.6 else 'Routine / No Delay'
        
        # 2. Run Decision Model
        features_dec = {
            'delay_hrs': delay_hrs,
            'shipment_priority': shipment_priority,
            'customer_priority': customer_priority,
            'sla_type': sla_type,
            'penalty_exposure_inr': penalty_exposure,
            'business_impact_score': penalty_exposure * (delay_hrs / 24.0),
            'root_cause_label': root_cause
        }
        
        recommended_action = model_service.predict_decision(features_dec)
        
        st.markdown("---")
        st.markdown("### AI Analysis Results")
        
        col_res1, col_res2 = st.columns(2)
        with col_res1:
            st.metric("Predicted Actual ETA", f"{predicted_actual_eta:.1f} Hrs")
            st.metric("Predicted Delay", f"{delay_hrs:.1f} Hrs", delta_color="inverse", delta=f"{delay_hrs:.1f} Hrs" if delay_hrs > 0 else "On Time")
            st.info(f"**Primary Root Cause:** {root_cause}")
            
        with col_res2:
            st.markdown("#### Recommended Workflow Action")
            if "Escalate" in recommended_action:
                st.error(f"🚨 {recommended_action}")
            else:
                st.success(f"✅ {recommended_action}")
                
            reasoning = explain_decision(delay_hrs, penalty_exposure, customer_priority, root_cause, recommended_action)
            st.write(f"**AI Reasoning:** {reasoning}")
