import pandas as pd
import numpy as np
import random
import os

def generate_dataset(num_samples=10000):
    np.random.seed(42)
    random.seed(42)
    
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow']
    vehicle_types = ['FTL', 'PTL', 'Light Commercial', 'Reefer']
    
    data = []
    
    for i in range(num_samples):
        origin, destination = random.sample(cities, 2)
        distance_km = np.random.uniform(100, 2500)
        
        vehicle_type = random.choice(vehicle_types)
        weather_factor = np.random.uniform(0.1, 1.0)
        traffic_factor = np.random.uniform(0.1, 1.0)
        
        hub_dwell_hrs = np.random.exponential(scale=1.5)
        driver_halt_hrs = np.random.exponential(scale=2.0)
        
        # Calculate actual delay hrs roughly based on factors
        actual_delay_hrs = (distance_km / 1000) * traffic_factor * 2 + (weather_factor * 1.5) + hub_dwell_hrs + driver_halt_hrs
        
        # Add some random noise
        actual_delay_hrs += np.random.normal(0, 0.5)
        actual_delay_hrs = max(0, actual_delay_hrs)
        
        # Business factors
        customer_tier = np.random.choice(['Enterprise', 'Mid-Market', 'Standard'], p=[0.2, 0.3, 0.5])
        
        if vehicle_type == 'Reefer':
            cargo_type = 'Perishable'
        else:
            cargo_type = np.random.choice(['Perishable', 'High-Value', 'Standard'], p=[0.1, 0.2, 0.7])
            
        # SLA Penalty
        base_penalty = {'Enterprise': 5000, 'Mid-Market': 1000, 'Standard': 200}
        cargo_multiplier = {'Perishable': 2.0, 'High-Value': 1.5, 'Standard': 1.0}
        
        sla_penalty_inr = base_penalty[customer_tier] * cargo_multiplier[cargo_type]
        if actual_delay_hrs > 5:
            sla_penalty_inr *= 2 # Increased penalty for severe delays
            
        # Delay Cause Logic
        if weather_factor > 0.8:
            delay_cause = 'Weather'
        elif traffic_factor > 0.8:
            delay_cause = 'Traffic'
        elif hub_dwell_hrs > 3:
            delay_cause = 'Hub Congestion'
        elif driver_halt_hrs > 4:
            delay_cause = 'Driver Halt'
        else:
            delay_cause = np.random.choice(['Traffic', 'Hub Congestion', 'Routine'])
            
        # Decision Logic (communication_workflow)
        if actual_delay_hrs < 1.0:
            workflow = 'Auto-Notify Driver Only'
        else:
            # Conditions for human escalation
            if customer_tier == 'Enterprise' or cargo_type == 'Perishable' or sla_penalty_inr > 3000 or actual_delay_hrs > 10:
                workflow = 'Escalate to Human Control Tower'
            elif actual_delay_hrs > 3:
                workflow = 'Auto-Notify Driver + Customer'
            else:
                workflow = np.random.choice(['Auto-Notify Driver Only', 'Auto-Notify Driver + Customer'], p=[0.7, 0.3])
                
        data.append({
            'trip_id': f"TRP-{10000+i}",
            'origin': origin,
            'destination': destination,
            'distance_km': round(distance_km, 2),
            'vehicle_type': vehicle_type,
            'weather_factor': round(weather_factor, 2),
            'traffic_factor': round(traffic_factor, 2),
            'hub_dwell_hrs': round(hub_dwell_hrs, 2),
            'driver_halt_hrs': round(driver_halt_hrs, 2),
            'actual_delay_hrs': round(actual_delay_hrs, 2),
            'customer_tier': customer_tier,
            'cargo_type': cargo_type,
            'sla_penalty_inr': int(sla_penalty_inr),
            'delay_cause': delay_cause,
            'communication_workflow': workflow
        })
        
    df = pd.DataFrame(data)
    os.makedirs('data', exist_ok=True)
    file_path = os.path.join('data', 'logistics_trips.csv')
    df.to_csv(file_path, index=False)
    print(f"Generated {num_samples} records and saved to {file_path}")

if __name__ == "__main__":
    generate_dataset()
