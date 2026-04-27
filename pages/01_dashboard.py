import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.title("NETWORK HEALTH CONSOLE")
st.markdown("FLEET PERFORMANCE AT A GLANCE — ON-TIME DELIVERY, UTILIZATION, COST METRICS")

@st.cache_data
def load_data():
    df = pd.read_csv('data/logistics_trips.csv')
    
    # City coordinates mapping for India
    city_coords = {
        'Mumbai': [19.0760, 72.8777], 'Delhi': [28.7041, 77.1025],
        'Bangalore': [12.9716, 77.5946], 'Chennai': [13.0827, 80.2707],
        'Kolkata': [22.5726, 88.3639], 'Hyderabad': [17.3850, 78.4867],
        'Pune': [18.5204, 73.8567], 'Ahmedabad': [23.0225, 72.5714],
        'Jaipur': [26.9124, 75.7873], 'Lucknow': [26.8467, 80.9462],
        'Surat': [21.1702, 72.8311]
    }
    
    df['lat'] = df['origin'].map(lambda x: city_coords.get(x, [0,0])[0])
    df['lon'] = df['origin'].map(lambda x: city_coords.get(x, [0,0])[1])
    
    # Add a little jitter so points don't perfectly overlap
    np.random.seed(42)
    df['lat'] += np.random.normal(0, 0.1, len(df))
    df['lon'] += np.random.normal(0, 0.1, len(df))
    
    def get_risk_color(delay_hrs):
        if delay_hrs == 0: return 'On Time'
        elif delay_hrs < 4: return 'At Risk (Yellow)'
        else: return 'SLA Breach (Red)'
        
    df['risk_status'] = df['delay_hrs'].apply(get_risk_color)
    return df

df = load_data()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Active Trips", f"{len(df):,}")
with col2:
    volatility = (len(df[df['delay_hrs'] > 0]) / len(df)) * 100
    st.metric("Network Delay Volatility", f"{volatility:.1f}%")
with col3:
    st.metric("SLA Penalty Exposure", f"₹{df['penalty_exposure_inr'].sum():,.0f}")

st.markdown("---")
with st.container():
    st.markdown("### GEOSPATIAL FLEET TRACKING")
    # Map using Plotly Mapbox
    color_map = {'On Time': '#10b981', 'At Risk (Yellow)': '#f59e0b', 'SLA Breach (Red)': '#ef4444'}
    fig_map = px.scatter_mapbox(
        df.head(1000), 
        lat="lat", lon="lon", 
        color="risk_status", 
        color_discrete_map=color_map,
        hover_name="trip_id",
        hover_data=["route_corridor", "delay_hrs", "root_cause_label"],
        zoom=3.5, 
        center={"lat": 22.0, "lon": 79.0},
        mapbox_style="carto-darkmatter",
        height=500
    )
    fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    st.plotly_chart(fig_map, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

col_left, col_right = st.columns(2)

with col_left:
    with st.container():
        st.markdown("### FINANCIAL IMPACT BY ROOT CAUSE")
        cause_penalty = df[df['root_cause_label'] != 'Routine / No Delay'].groupby('root_cause_label')['penalty_exposure_inr'].sum().reset_index()
        cause_penalty = cause_penalty.sort_values('penalty_exposure_inr', ascending=False)
        
        fig_waterfall = go.Figure(go.Waterfall(
            name="Penalties", orientation="v",
            measure=["relative"] * len(cause_penalty),
            x=cause_penalty['root_cause_label'],
            textposition="outside",
            text=[f"₹{val/1000000:.1f}M" for val in cause_penalty['penalty_exposure_inr']],
            y=cause_penalty['penalty_exposure_inr'],
            connector={"line":{"color":"rgb(63, 63, 63)"}},
            decreasing={"marker":{"color":"#10b981"}},
            increasing={"marker":{"color":"#ef4444"}},
            totals={"marker":{"color":"#3b82f6"}}
        ))
        fig_waterfall.update_layout(margin=dict(t=30, b=0, l=0, r=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_waterfall, use_container_width=True)

with col_right:
    with st.container():
        st.markdown("### ROOT CAUSE DISTRIBUTION")
        delay_df = df[df['root_cause_label'] != 'Routine / No Delay']
        fig1 = px.pie(delay_df, names='root_cause_label', hole=0.7, color_discrete_sequence=px.colors.qualitative.Set2)
        fig1.update_layout(margin=dict(t=0, b=0, l=0, r=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig1, use_container_width=True)
