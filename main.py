from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import numpy as np
import os

app = FastAPI(title="Smart Logistics Brain API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load models and encoders globally
eta_model = None
dec_model = None
encoders = None

@app.on_event("startup")
def load_models():
    global eta_model, dec_model, encoders
    try:
        if os.path.exists('models/eta_regressor.joblib'):
            eta_model = joblib.load('models/eta_regressor.joblib')
            dec_model = joblib.load('models/decision_classifier.joblib')
            encoders = joblib.load('models/encoders.joblib')
            print("Models loaded successfully.")
        else:
            print("Models not found. Please train models first.")
    except Exception as e:
        print(f"Error loading models: {e}")

class TripInput(BaseModel):
    trip_id: str
    origin: str
    destination: str
    distance_km: float
    vehicle_type: str
    weather_factor: float
    traffic_factor: float
    hub_dwell_hrs: float
    driver_halt_hrs: float
    customer_tier: str
    cargo_type: str
    sla_penalty_inr: int

@app.post("/predict")
def predict_trip(trip: TripInput):
    if not eta_model:
        return {"error": "Models not loaded"}
        
    # 1. ETA Prediction Layer
    # Prepare features for ETA model
    vehicle_encoded = encoders['vehicle_type'].transform([trip.vehicle_type])[0]
    
    eta_features = pd.DataFrame([{
        'distance_km': trip.distance_km,
        'vehicle_type': vehicle_encoded,
        'weather_factor': trip.weather_factor,
        'traffic_factor': trip.traffic_factor,
        'hub_dwell_hrs': trip.hub_dwell_hrs,
        'driver_halt_hrs': trip.driver_halt_hrs
    }])
    
    predicted_delay_hrs = float(eta_model.predict(eta_features)[0])
    predicted_delay_hrs = max(0, predicted_delay_hrs)
    
    # Infer Delay Cause
    if trip.weather_factor > 0.8:
        delay_cause = 'Weather'
    elif trip.traffic_factor > 0.8:
        delay_cause = 'Traffic'
    elif trip.hub_dwell_hrs > 3:
        delay_cause = 'Hub Congestion'
    elif trip.driver_halt_hrs > 4:
        delay_cause = 'Driver Halt'
    else:
        delay_cause = 'Traffic' # Default fallback
        
    if delay_cause not in encoders['delay_cause'].classes_:
        delay_cause = encoders['delay_cause'].classes_[0]

    # 2. Decision Brain Layer
    customer_tier_enc = encoders['customer_tier'].transform([trip.customer_tier])[0]
    cargo_type_enc = encoders['cargo_type'].transform([trip.cargo_type])[0]
    delay_cause_enc = encoders['delay_cause'].transform([delay_cause])[0]
    
    dec_features = pd.DataFrame([{
        'actual_delay_hrs': predicted_delay_hrs,
        'customer_tier': customer_tier_enc,
        'cargo_type': cargo_type_enc,
        'sla_penalty_inr': trip.sla_penalty_inr,
        'delay_cause': delay_cause_enc
    }])
    
    pred_class_encoded = dec_model.predict(dec_features)[0]
    workflow = encoders['communication_workflow'].inverse_transform([pred_class_encoded])[0]
    
    # Generate Explanation
    reasons = []
    if trip.customer_tier == 'Enterprise': reasons.append("High priority Enterprise customer.")
    if trip.cargo_type == 'Perishable': reasons.append("Cargo is Perishable (high risk).")
    if trip.sla_penalty_inr > 3000: reasons.append(f"High financial SLA penalty risk (₹{trip.sla_penalty_inr}).")
    if predicted_delay_hrs > 5: reasons.append(f"Severe predicted delay ({predicted_delay_hrs:.1f} hrs).")
    
    explanation = " ".join(reasons) if reasons else f"Routine handling for {predicted_delay_hrs:.1f} hr delay."

    return {
        "trip_id": trip.trip_id,
        "predicted_delay_hrs": round(predicted_delay_hrs, 2),
        "delay_cause": delay_cause,
        "communication_workflow": workflow,
        "explanation": explanation,
        "business_impact_score": round(predicted_delay_hrs * trip.sla_penalty_inr, 2)
    }

@app.get("/trips")
def get_sample_trips():
    # Return a few sample trips from the dataset to populate the UI initially
    try:
        df = pd.read_csv('data/logistics_trips.csv')
        samples = df.sample(20, random_state=np.random.randint(0,1000)).to_dict(orient="records")
        return samples
    except Exception:
        return []
