import streamlit as st
from database import load_dataset
from reports import generate_csv_bytes, generate_pdf_report
from prediction import train_and_evaluate_regression


def render():
    st.title("📄 Reports & Exports")
    st.caption("Download clean datasets (CSV) and formatted executive & ML evaluation summaries (PDF).")

    df = load_dataset()
    if df.empty:
        st.warning("No records available to export.")
        return

    crop_opt = st.selectbox("Select Commodity Scope", ["All Commodities"] + sorted(df["Crop_Type"].unique().tolist()))
    export_df = df if crop_opt == "All Commodities" else df[df["Crop_Type"] == crop_opt]

    st.write(f"**Records included in export:** {len(export_df)}")
    st.dataframe(export_df.head(10), use_container_width=True, hide_index=True)

    metrics_df = st.session_state.get("last_reg_metrics")
    if metrics_df is None and len(df) >= 10:
        metrics_df = train_and_evaluate_regression(df)["metrics"]

    col1, col2 = st.columns(2)
    with col1:
        csv_data = generate_csv_bytes(export_df)
        st.download_button(
            label="📥 Download Dataset as CSV",
            data=csv_data,
            file_name="palays_corns_report.csv",
            mime="text/csv",
            use_container_width=True,
            type="primary",
        )

    with col2:
        pdf_data = generate_pdf_report(
            export_df,
            metrics_df=metrics_df,
            report_title=f"Executive Report ({crop_opt})",
        )
        st.download_button(
            label="📑 Download Executive Summary as PDF",
            data=pdf_data,
            file_name="palays_corns_executive_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
