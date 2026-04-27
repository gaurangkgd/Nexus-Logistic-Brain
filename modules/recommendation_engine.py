def get_root_cause(weather: float, traffic: float, dwell_hrs: float, vehicle_health: float, driver_score: float, route_risk: float):
    factors = {
        'Severe Weather': weather,
        'Traffic Congestion': traffic,
        'Hub Bottleneck': dwell_hrs / 5.0,
        'Vehicle Breakdown': 1.0 - vehicle_health,
        'Route Incident': route_risk * (1.0 - driver_score)
    }
    max_factor = max(factors, key=factors.get)
    if factors[max_factor] > 0.6:
        return max_factor
    return 'Routine / No Delay'

def explain_decision(delay_hrs: float, penalty: float, customer_priority: str, root_cause: str, recommendation: str):
    reasons = []
    if customer_priority == 'Tier 1 (Enterprise)':
        reasons.append("High-priority Enterprise SLA.")
    if penalty > 10000:
        reasons.append(f"Severe financial penalty exposure (₹{penalty:,.0f}).")
    if root_cause != 'Routine / No Delay':
        reasons.append(f"Driven by {root_cause}.")
        
    explanation = " ".join(reasons)
    if not explanation:
        explanation = f"Routine operational adjustment for {delay_hrs:.1f} hr delay."
        
    return explanation
