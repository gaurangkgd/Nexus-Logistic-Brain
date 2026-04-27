def determine_stakeholders(delay_hrs: float, customer_priority: str, root_cause: str):
    """Determine who needs to be notified based on business rules."""
    notify_customer = True if delay_hrs > 2 or customer_priority == 'Tier 1 (Enterprise)' else False
    notify_shipper = True if delay_hrs > 1 else False
    notify_hub_manager = True if root_cause == 'Hub Bottleneck' else False
    
    stakeholders = []
    if notify_customer: stakeholders.append("Customer")
    if notify_shipper: stakeholders.append("Shipper/Driver")
    if notify_hub_manager: stakeholders.append("Hub Manager")
    
    return stakeholders

def determine_escalation(delay_hrs: float, penalty_exposure: float, customer_priority: str):
    """Determine if manual human escalation is required or if automation suffices."""
    if delay_hrs > 0 and (penalty_exposure > 20000 or customer_priority == 'Tier 1 (Enterprise)'):
        return True # Escalate
    return False # Automate
