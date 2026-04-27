import pandas as pd
import numpy as np
import random
import os

def generate_logistics_data(num_samples=10000):
    np.random.seed(42)
    random.seed(42)
    
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow', 'Surat']
    vehicle_types = ['FTL', 'PTL', 'Reefer', 'Container', 'Light Commercial']
    sla_types = ['Next-Day', 'Standard', 'Express', 'Time-Definite']
    shipment_priorities = ['High', 'Medium', 'Low']
    customer_priorities = ['Tier 1 (Enterprise)', 'Tier 2 (Mid-Market)', 'Tier 3 (Standard)']
    route_types = ['National Highway', 'State Highway', 'Expressway']
    
    data = []
    
    for i in range(num_samples):
        origin, destination = random.sample(cities, 2)
        route_corridor = f"{origin} -> {destination}"
        distance_km = np.random.uniform(100, 2500)
        
        vehicle_type = random.choice(vehicle_types)
        sla_type = random.choice(sla_types)
        shipment_priority = random.choice(shipment_priorities)
        customer_priority = random.choice(customer_priorities)
        route_type = random.choice(route_types)
        
        # Physical / Environment Factors
        weather_severity = np.random.uniform(0, 1.0) # 0 to 1
        traffic_intensity = np.random.uniform(0, 1.0)
        route_risk = np.random.uniform(0, 1.0)
        
        # Operational Factors
        hub_queue_min = np.random.exponential(scale=60) 
        dwell_time_hrs = hub_queue_min / 60.0 + np.random.uniform(0, 2)
        driver_behavior_score = np.random.uniform(0.5, 1.0) # Lower is worse
        vehicle_health_score = np.random.uniform(0.5, 1.0)
        
        # Calculate Base ETA and Actual ETA
        ideal_eta_hrs = distance_km / 50.0
        
        # Delay logic
        delay_hrs = 0
        root_cause_label = 'Routine / No Delay'
        
        # Determine root cause if any
        factors = {
            'Severe Weather': weather_severity,
            'Traffic Congestion': traffic_intensity,
            'Hub Bottleneck': dwell_time_hrs / 5.0, # Normalizing dwell time impact
            'Vehicle Breakdown': 1.0 - vehicle_health_score,
            'Route Incident': route_risk * (1.0 - driver_behavior_score)
        }
        
        max_factor = max(factors, key=factors.get)
        max_val = factors[max_factor]
        
        if max_val > 0.6:
            root_cause_label = max_factor
            delay_hrs = np.random.uniform(2, 12) * max_val
            
        actual_eta_hrs = ideal_eta_hrs + delay_hrs
        
        # Business Impact
        penalty_exposure = 0
        if delay_hrs > 0:
            base_penalty = {'Tier 1 (Enterprise)': 5000, 'Tier 2 (Mid-Market)': 1000, 'Tier 3 (Standard)': 0}[customer_priority]
            sla_multiplier = {'Time-Definite': 3, 'Next-Day': 2, 'Express': 1.5, 'Standard': 1}[sla_type]
            penalty_exposure = base_penalty * sla_multiplier * delay_hrs
            
        business_impact_score = penalty_exposure * (delay_hrs / 24.0)
        
        # Decision Intelligence Logic (Ground Truth)
        notify_customer = 1 if delay_hrs > 2 or customer_priority == 'Tier 1 (Enterprise)' else 0
        notify_shipper = 1 if delay_hrs > 1 else 0
        notify_hub_manager = 1 if root_cause_label == 'Hub Bottleneck' else 0
        
        escalation_required = 0
        automation_allowed = 1
        recommended_action = 'Monitor System'
        
        if delay_hrs > 0:
            if penalty_exposure > 20000 or customer_priority == 'Tier 1 (Enterprise)':
                escalation_required = 1
                automation_allowed = 0
                if root_cause_label == 'Hub Bottleneck':
                    recommended_action = 'Escalate to Hub Director & Reroute'
                elif root_cause_label == 'Vehicle Breakdown':
                    recommended_action = 'Dispatch Backup Vehicle Immediately'
                else:
                    recommended_action = 'Assign Dedicated KAM (Key Account Manager)'
            elif delay_hrs > 4:
                recommended_action = 'Auto-Trigger Priority SLA Apology Protocol'
            else:
                recommended_action = 'Auto-Update Expected Delivery Window'
        
        data.append({
            'trip_id': f"TRP-{10000+i}",
            'origin': origin,
            'destination': destination,
            'route_corridor': route_corridor,
            'route_type': route_type,
            'distance_km': round(distance_km, 2),
            'vehicle_type': vehicle_type,
            'sla_type': sla_type,
            'shipment_priority': shipment_priority,
            'customer_priority': customer_priority,
            'weather_severity': round(weather_severity, 2),
            'traffic_intensity': round(traffic_intensity, 2),
            'route_risk': round(route_risk, 2),
            'hub_queue_min': round(hub_queue_min, 1),
            'dwell_time_hrs': round(dwell_time_hrs, 2),
            'driver_behavior_score': round(driver_behavior_score, 2),
            'vehicle_health_score': round(vehicle_health_score, 2),
            'ideal_eta_hrs': round(ideal_eta_hrs, 2),
            'actual_eta_hrs': round(actual_eta_hrs, 2),
            'delay_hrs': round(delay_hrs, 2),
            'root_cause_label': root_cause_label,
            'penalty_exposure_inr': round(penalty_exposure, 0),
            'business_impact_score': round(business_impact_score, 2),
            'notify_customer': notify_customer,
            'notify_shipper': notify_shipper,
            'notify_hub_manager': notify_hub_manager,
            'escalation_required': escalation_required,
            'automation_allowed': automation_allowed,
            'recommended_action': recommended_action
        })
        
    df = pd.DataFrame(data)
    os.makedirs('data', exist_ok=True)
    file_path = os.path.join('data', 'logistics_trips.csv')
    df.to_csv(file_path, index=False)
    print(f"Generated {num_samples} records and saved to {file_path}")

if __name__ == "__main__":
    generate_logistics_data()
