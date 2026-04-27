import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, accuracy_score, classification_report

def train_models():
    print("Loading expanded logistics dataset...")
    df = pd.read_csv('data/logistics_trips.csv')
    
    os.makedirs('models', exist_ok=True)
    encoders = {}
    
    # ---------------------------------------------------------
    # Layer 1: ETA Prediction (XGBoost Regressor)
    # ---------------------------------------------------------
    print("Training ETA Model (Layer 1)...")
    eta_features = [
        'distance_km', 'vehicle_type', 'route_type', 'weather_severity', 
        'traffic_intensity', 'route_risk', 'hub_queue_min', 'dwell_time_hrs', 
        'driver_behavior_score', 'vehicle_health_score'
    ]
    eta_target = 'actual_eta_hrs'
    
    X_eta = df[eta_features].copy()
    y_eta = df[eta_target]
    
    # Encode categorical features for ETA model
    for col in ['vehicle_type', 'route_type']:
        le = LabelEncoder()
        X_eta[col] = le.fit_transform(X_eta[col])
        encoders[col] = le
    
    X_train_eta, X_test_eta, y_train_eta, y_test_eta = train_test_split(X_eta, y_eta, test_size=0.2, random_state=42)
    
    eta_model = XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
    eta_model.fit(X_train_eta, y_train_eta)
    
    eta_preds = eta_model.predict(X_test_eta)
    eta_mae = mean_absolute_error(y_test_eta, eta_preds)
    print(f"ETA Model MAE: {eta_mae:.2f} hours")
    
    joblib.dump(eta_model, 'models/eta_regressor.joblib')
    
    # ---------------------------------------------------------
    # Layer 2: Decision Brain (Random Forest Classifier)
    # ---------------------------------------------------------
    print("Training Decision Brain Model (Layer 2)...")
    decision_features = [
        'delay_hrs', 'shipment_priority', 'customer_priority', 'sla_type', 
        'penalty_exposure_inr', 'business_impact_score', 'root_cause_label'
    ]
    decision_target = 'recommended_action'
    
    X_dec = df[decision_features].copy()
    y_dec = df[decision_target]
    
    # Encode categorical features for Decision model
    for col in ['shipment_priority', 'customer_priority', 'sla_type', 'root_cause_label']:
        le = LabelEncoder()
        X_dec[col] = le.fit_transform(X_dec[col])
        encoders[col] = le
        
    # Encode target
    le_target = LabelEncoder()
    y_dec_encoded = le_target.fit_transform(y_dec)
    encoders['recommended_action'] = le_target
    
    X_train_dec, X_test_dec, y_train_dec, y_test_dec = train_test_split(X_dec, y_dec_encoded, test_size=0.2, random_state=42)
    
    dec_model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=12)
    dec_model.fit(X_train_dec, y_train_dec)
    
    dec_preds = dec_model.predict(X_test_dec)
    dec_acc = accuracy_score(y_test_dec, dec_preds)
    print(f"\nDecision Brain Accuracy: {dec_acc:.4f}")
    
    joblib.dump(dec_model, 'models/decision_classifier.joblib')
    joblib.dump(encoders, 'models/encoders.joblib')
    
    print("Models and encoders saved successfully.")

if __name__ == "__main__":
    train_models()
