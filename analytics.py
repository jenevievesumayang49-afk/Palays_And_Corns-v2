import streamlit as st
from database import load_dataset
from analytics import (
    plot_yield_by_crop,
    plot_regional_distribution,
    plot_seasonal_trends,
    plot_rainfall_vs_yield,
    plot_correlation_heatmap,
)


def render():
    st.title("📈 Data Analytics & Visualization")
    st.caption("Interactive exploratory analysis for Palay (Rice) and Corn production, climate factors, and regional trends.")

    df = load_dataset()
    if df.empty:
        st.warning("No dataset records found. Please upload or add records in Dataset Management.")
        return

    crop_sel = st.multiselect(
        "Filter Commodities",
        options=sorted(df["Crop_Type"].unique()),
        default=sorted(df["Crop_Type"].unique()),
    )
    filtered = df[df["Crop_Type"].isin(crop_sel)] if crop_sel else df

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(plot_yield_by_crop(filtered), use_container_width=True)
    with col2:
        st.plotly_chart(plot_regional_distribution(filtered), use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(plot_seasonal_trends(filtered), use_container_width=True)
    with col4:
        st.plotly_chart(plot_rainfall_vs_yield(filtered), use_container_width=True)

    st.plotly_chart(plot_correlation_heatmap(filtered), use_container_width=True)

    with st.expander("View Descriptive Statistics Table"):
        st.dataframe(filtered.describe().T, use_container_width=True)
