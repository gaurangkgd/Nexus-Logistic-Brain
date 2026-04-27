import streamlit as st
import pandas as pd
import plotly.express as px

st.title("HUB STRESS ANALYZER")
st.markdown("IDENTIFY BOTTLENECKED HUBS RANKED BY DELAY FREQUENCY AND SEVERITY")

@st.cache_data
def load_data():
    return pd.read_csv('data/logistics_trips.csv')

df = load_data()

# Calculate Hub metrics
# Origin hub
hub_df = df.groupby('origin').agg(
    avg_queue=('hub_queue_min', 'mean'),
    trips=('trip_id', 'count'),
    delay_events=('delay_hrs', lambda x: (x > 1).sum())
).reset_index().rename(columns={'origin': 'hub_name'})

hub_df['betweenness_vulnerability'] = hub_df['delay_events'] / hub_df['trips']

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Operational Hub Ledger")
    st.dataframe(hub_df[['hub_name', 'avg_queue', 'trips']].sort_values('avg_queue', ascending=False), hide_index=True)

with col2:
    st.markdown("#### Graph-Based Bottleneck Intelligence")
    fig = px.scatter(
        hub_df, 
        x='avg_queue', 
        y='hub_name', 
        size='trips', 
        color='betweenness_vulnerability',
        color_continuous_scale='Reds',
        title='Hub Centrality vs. Latency'
    )
    fig.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig, use_container_width=True)
