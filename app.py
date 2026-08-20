import urllib.parse
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px

# Page Setup & Compact View Configuration
st.set_page_config(page_title="Kenya PCAs Dashboard", layout="wide")

st.title("Kenya Protected and Conserved Areas Dashboard")

# Load Dataset
df = pd.read_csv("Kenya_Biodiversity_Data_csv.csv")

# --- SIDEBAR: PCA SELECTION ---
st.sidebar.header("PCA Selection")
pca_list = ["All PCAs"] + sorted(df["NAME"].dropna().unique().tolist())
selected_pca = st.sidebar.selectbox("Select a PCA:", pca_list)

# Dynamic Data Filtering
if selected_pca != "All PCAs":
    filtered_df = df[df["NAME"] == selected_pca]
else:
    filtered_df = df.copy()

# --- ROW 1: KPI METRICS ---
col1, col2, col3 = st.columns(3)
col1.metric("Total PCAs", len(filtered_df))
col2.metric("Total Proteced Area in Kenya (km²)", f"{filtered_df['GIS_AREA'].sum():,.2f}")
col3.metric("National / International", f"{len(filtered_df[filtered_df['DESIG_TYPE']=='National'])} / {len(filtered_df[filtered_df['DESIG_TYPE']=='International'])}")

st.markdown("---")

# --- DYNAMIC MAP LINK GENERATION ---
base_map_url = "https://arcg.is/Dy18L1"

# Append ?find= query parameter to command ArcGIS map to pan & search for the PCA
if selected_pca != "All PCAs":
    encoded_pca = urllib.parse.quote(selected_pca)
    map_url = f"{base_map_url}?find={encoded_pca}"
else:
    map_url = base_map_url

# --- ROW 2: ONE-PAGE COMPACT GRID (3 COLUMNS) ---
map_col, chart_col1, chart_col2 = st.columns([1.3, 1, 1])

# Column 1: Dynamic ArcGIS Web Map
with map_col:
    st.subheader("Knya protected Area Web Map")
    components.iframe(map_url, height=480, scrolling=True)

# Column 2: IUCN Donut Chart & Simplified Top 10 Table
with chart_col1:
    st.subheader("IUCN Category")
    iucn_counts = filtered_df["IUCN_CAT"].value_counts().reset_index()
    iucn_counts.columns = ["IUCN Category", "Count"]
    fig_pie = px.pie(
        iucn_counts, 
        names="IUCN Category", 
        values="Count", 
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig_pie.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=200)
    st.plotly_chart(fig_pie, use_container_width=True)

    st.subheader("Top 10 PCAs by Area")
    top10_df = filtered_df[["NAME", "GIS_AREA"]].sort_values(by="GIS_AREA", ascending=False).head(10)
    top10_df.columns = ["Name", "GIS Area (km²)"]
    st.dataframe(top10_df, hide_index=True, use_container_width=True, height=210)

# Column 3: Designation Bar Chart
with chart_col2:
    st.subheader("Designation")
    desig_counts = filtered_df["DESIG_ENG"].value_counts().reset_index().head(10)
    desig_counts.columns = ["Designation", "Count"]
    fig_bar = px.bar(
        desig_counts, 
        x="Designation", 
        y="Count", 
        color="Designation",
        color_discrete_sequence=px.colors.qualitative.Safe
    )
    fig_bar.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=450, showlegend=False)
    st.plotly_chart(fig_bar, use_container_width=True)
