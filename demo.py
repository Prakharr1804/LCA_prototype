import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------
# Sample Dataset (Dummy Data)
# -----------------------------
data = {
    "Material": ["Aluminum", "Aluminum", "Steel", "Steel", "Copper", "Copper"],
    "Route": ["Raw", "Recycled", "Raw", "Recycled", "Raw", "Recycled"],
    "Energy_kWh": [15000, 4500, 8000, 3500, 7000, 2500],
    "CO2_t": [9, 3, 4, 1.5, 3.5, 1.2],
    "Water_m3": [5, 1.5, 3, 1, 2.5, 0.8],
    "RecyclingRate": [0, 70, 0, 60, 0, 65]
}
df = pd.DataFrame(data)

# -----------------------------
# Streamlit App
# -----------------------------
st.set_page_config(page_title="LCA Prototype", layout="wide")
st.title("♻️ LCA Prototype for Circular Metallurgy & Mining")

# User Inputs
material = st.selectbox("Select Material", df["Material"].unique())
route = st.radio("Select Route", ["Raw", "Recycled"])

selected = df[(df["Material"] == material) & (df["Route"] == route)].iloc[0]

# Display Key Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Material", material)
col2.metric("Route", route)
col3.metric("CO₂ Emissions (t/ton)", selected["CO2_t"])
col4.metric("Circularity (%)", selected["RecyclingRate"])

# Comparison with other route
other_route = "Recycled" if route == "Raw" else "Raw"
compare = df[(df["Material"] == material) & (df["Route"] == other_route)].iloc[0]

st.subheader("Comparison with Alternative Route")
comparison = pd.DataFrame({
    "Impact": ["Energy (kWh)", "CO₂ (t)", "Water (m³)"],
    route: [selected["Energy_kWh"], selected["CO2_t"], selected["Water_m3"]],
    other_route: [compare["Energy_kWh"], compare["CO2_t"], compare["Water_m3"]]
})
st.table(comparison)

fig = go.Figure()
fig.add_trace(go.Bar(x=comparison["Impact"], y=comparison[route], name=route))
fig.add_trace(go.Bar(x=comparison["Impact"], y=comparison[other_route], name=other_route))
fig.update_layout(barmode='group', title="Impact Comparison: {} vs {}".format(route, other_route))
st.plotly_chart(fig, use_container_width=True)

# Sankey Diagram for Circular Flow
st.subheader("Circular Flow Visualization")
labels = ["Raw Extraction", "Processing", "Use Phase", "End-of-Life", "Recycling"]

if route == "Raw":
    sources = [0, 1, 2, 3]
    targets = [1, 2, 3, 4]
    values = [selected["Energy_kWh"]/1000, selected["CO2_t"], selected["Water_m3"], selected["RecyclingRate"]]
else:
    sources = [4, 1, 2, 3]
    targets = [1, 2, 3, 4]
    values = [selected["Energy_kWh"]/1000, selected["CO2_t"], selected["Water_m3"], selected["RecyclingRate"]]

fig2 = go.Figure(go.Sankey(
    node=dict(pad=20, thickness=20, line=dict(color="black", width=0.5), label=labels),
    link=dict(source=sources, target=targets, value=values)
))
fig2.update_layout(title_text="Material Flow for {} - {} Route".format(material, route))
st.plotly_chart(fig2, use_container_width=True)

# AI-like Recommendation (Simple Rule-Based)
st.subheader("AI Recommendations")
if route == "Raw":
    st.info("Switching to Recycled {} reduces CO₂ by {:.1f} tons and energy by {:.0f} kWh per ton.".format(
        material, selected["CO2_t"] - compare["CO2_t"], selected["Energy_kWh"] - compare["Energy_kWh"]))
else:
    st.success("Using Recycled {} already saves {:.1f} tons CO₂ and {:.0f} kWh energy per ton compared to Raw production.".format(
        material, compare["CO2_t"] - selected["CO2_t"], compare["Energy_kWh"] - selected["Energy_kWh"]))

# Report Download (CSV)
report = comparison.to_csv(index=False).encode("utf-8")
st.download_button("Download Report (CSV)", data=report, file_name="LCA_report.csv", mime="text/csv")
