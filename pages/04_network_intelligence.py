import streamlit as st
import pandas as pd
import plotly.express as px

st.title("LANE EFFICIENCY LAB")
st.markdown("COMPARATIVE ANALYSIS OF BEST VS. WORST CORRIDORS AND PATH DISCOVERY")

@st.cache_data
def load_data():
    return pd.read_csv('data/logistics_trips.csv')

df = load_data()

# Corridor metrics
corridor_df = df.groupby('route_corridor').agg(
    avg_delay=('delay_hrs', 'mean'),
    trips=('trip_id', 'count')
).reset_index()

corridor_df = corridor_df[corridor_df['trips'] > 50] # Filter for meaningful volume

worst_corridors = corridor_df.sort_values('avg_delay', ascending=False).head(5)
best_corridors = corridor_df.sort_values('avg_delay', ascending=True).head(5)

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### TOP 5 EFFICIENCY CORRIDORS (BEST)")
    fig1 = px.bar(best_corridors, x='avg_delay', y='route_corridor', orientation='h', color_discrete_sequence=['#10b981'])
    fig1.update_layout(yaxis={'categoryorder':'total descending'}, xaxis_title="Avg Delay (hrs)", yaxis_title="Corridor")
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.markdown("#### TOP 5 CRITICAL BOTTLENECKS (WORST)")
    fig2 = px.bar(worst_corridors, x='avg_delay', y='route_corridor', orientation='h', color_discrete_sequence=['#ef4444'])
    fig2.update_layout(yaxis={'categoryorder':'total ascending'}, xaxis_title="Avg Delay (hrs)", yaxis_title="Corridor")
    st.plotly_chart(fig2, use_container_width=True)
