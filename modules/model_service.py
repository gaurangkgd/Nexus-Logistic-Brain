import joblib
import pandas as pd
import os
import streamlit as st

class ModelService:
    def __init__(self):
        self.eta_model = None
        self.decision_model = None
        self.encoders = None
        self._load_models()

    def _load_models(self):
        try:
            model_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
            self.eta_model = joblib.load(os.path.join(model_dir, 'eta_regressor.joblib'))
            self.decision_model = joblib.load(os.path.join(model_dir, 'decision_classifier.joblib'))
            self.encoders = joblib.load(os.path.join(model_dir, 'encoders.joblib'))
        except Exception as e:
            print(f"Error loading models: {e}")

    def predict_eta(self, features: dict) -> float:
        if not self.eta_model:
            return 0.0
            
        vehicle_enc = self.encoders['vehicle_type'].transform([features['vehicle_type']])[0]
        route_enc = self.encoders['route_type'].transform([features['route_type']])[0]
        
        df = pd.DataFrame([{
            'distance_km': features['distance_km'],
            'vehicle_type': vehicle_enc,
            'route_type': route_enc,
            'weather_severity': features['weather_severity'],
            'traffic_intensity': features['traffic_intensity'],
            'route_risk': features['route_risk'],
            'hub_queue_min': features['hub_queue_min'],
            'dwell_time_hrs': features['dwell_time_hrs'],
            'driver_behavior_score': features['driver_behavior_score'],
            'vehicle_health_score': features['vehicle_health_score']
        }])
        
        return float(self.eta_model.predict(df)[0])

    def predict_decision(self, features: dict) -> str:
        if not self.decision_model:
            return "Monitor System"
            
        def safe_transform(le, val):
            return le.transform([val])[0] if val in le.classes_ else le.transform([le.classes_[0]])[0]
            
        shipment_enc = safe_transform(self.encoders['shipment_priority'], features['shipment_priority'])
        customer_enc = safe_transform(self.encoders['customer_priority'], features['customer_priority'])
        sla_enc = safe_transform(self.encoders['sla_type'], features['sla_type'])
        cause_enc = safe_transform(self.encoders['root_cause_label'], features['root_cause_label'])
        
        df = pd.DataFrame([{
            'delay_hrs': features['delay_hrs'],
            'shipment_priority': shipment_enc,
            'customer_priority': customer_enc,
            'sla_type': sla_enc,
            'penalty_exposure_inr': features['penalty_exposure_inr'],
            'business_impact_score': features['business_impact_score'],
            'root_cause_label': cause_enc
        }])
        
        pred_encoded = self.decision_model.predict(df)[0]
        return self.encoders['recommended_action'].inverse_transform([pred_encoded])[0]

@st.cache_resource
def get_model_service():
    return ModelService()
