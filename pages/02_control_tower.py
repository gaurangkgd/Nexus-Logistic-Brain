import streamlit as st
import pandas as pd
from modules.model_service import get_model_service
from modules.decision_engine import determine_stakeholders, determine_escalation
from modules.recommendation_engine import explain_decision

model_service = get_model_service()

st.title("RISK COMMAND CENTER")
st.markdown("INTELLIGENCE INBOX OF ACTIVE RISKY TRIPS")

@st.cache_data
def load_data():
    return pd.read_csv('data/logistics_trips.csv')

df = load_data()

# Filter risky trips
risky_df = df[df['delay_hrs'] > 1].sort_values('business_impact_score', ascending=False).head(50)

col1, col2 = st.columns([1.2, 1])

with col1:
    st.markdown("#### High-Risk Active Shipments")
    event = st.dataframe(
        risky_df[['trip_id', 'route_corridor', 'customer_priority', 'delay_hrs', 'penalty_exposure_inr']], 
        use_container_width=True,
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row"
    )

with col2:
    st.markdown("#### Action & Explainability Panel")
    if event.selection and event.selection.rows:
        selected_idx = event.selection.rows[0]
        trip = risky_df.iloc[selected_idx].to_dict()
        
        st.info(f"**Selected Shipment:** {trip['trip_id']} ({trip['route_corridor']})")
        
        st.markdown("##### 1. Exception Details")
        st.write(f"**Why was this flagged?** Primary cause is {trip['root_cause_label']}.")
        st.write(f"**Severity:** {trip['delay_hrs']} hours delay predicted.")
        st.write(f"**Business Impact:** High sensitivity. Potential SLA penalty of **₹{trip['penalty_exposure_inr']:,.0f}** for a {trip['customer_priority']} customer.")
        
        st.markdown("##### 2. Communication Workflow")
        stakeholders = []
        if trip['notify_customer'] == 1: stakeholders.append("Customer (WhatsApp)")
        if trip['notify_shipper'] == 1: stakeholders.append("Driver/Shipper (SMS)")
        if trip['notify_hub_manager'] == 1: stakeholders.append("Hub Manager (Dashboard Alert)")
        
        st.write(f"**Who should be informed?** {', '.join(stakeholders) if stakeholders else 'No outbound notifications required.'}")
        
        escalate = trip['escalation_required'] == 1
        st.write(f"**Handling Protocol:** {'Manual Escalation Required' if escalate else 'Auto-Notification Allowed'}")
        
        st.markdown("##### 3. Decision Engine Recommendation")
        action = trip['recommended_action']
        
        if escalate:
            st.error(f"**Recommended Next Action:** {action}")
        else:
            st.success(f"**Recommended Next Action:** {action}")
            
        reasoning = explain_decision(
            trip['delay_hrs'], trip['penalty_exposure_inr'], 
            trip['customer_priority'], trip['root_cause_label'], action
        )
        st.markdown(f"> **AI Reasoning:** _{reasoning}_")
            
    else:
        st.write("Select a risky shipment from the inbox to view the explainability panel.")
