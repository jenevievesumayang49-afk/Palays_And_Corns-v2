import streamlit as st
from database import load_dataset, get_setting
from data_processing import get_summary_kpis
from analytics import plot_yield_by_crop, plot_seasonal_trends


def render():
    st.title("📊 Executive Dashboard")
    st.caption("Overview of Palay (Rice) and Corn inventory, production yield, and stock alerts.")

    df = load_dataset()
    kpis = get_summary_kpis(df)
    threshold = float(get_setting("low_stock_threshold_mt", "10.0"))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Production Yield", f"{kpis['total_yield_mt']:,.2f} MT", f"{kpis['total_records']} records")
    c2.metric("Current Warehouse Stock", f"{kpis['total_stock_mt']:,.2f} MT", f"{kpis['total_area_ha']:,.1f} Ha")
    c3.metric("Estimated Total Value", f"₱{kpis['total_value_php']:,.2f}")
    c4.metric("Avg. Farmgate Price", f"₱{kpis['avg_price_php']:,.2f} / kg")

    st.divider()

    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(plot_yield_by_crop(df), use_container_width=True)
    with col_right:
        st.plotly_chart(plot_seasonal_trends(df), use_container_width=True)

    st.subheader("⚠️ Low Stock Inventory Alerts")
    low_stock_df = df[df["Current_Stock_MT"] < threshold]
    if low_stock_df.empty:
        st.success(f"All warehouse records are above the low-stock threshold ({threshold} MT).")
    else:
        st.warning(f"{len(low_stock_df)} record(s) have warehouse stock below {threshold} MT.")
        st.dataframe(
            low_stock_df[["Record_ID", "Region", "Crop_Type", "Variety", "Current_Stock_MT", "Yield_Status"]],
            use_container_width=True,
            hide_index=True,
        )
