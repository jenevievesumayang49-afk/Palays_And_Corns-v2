import streamlit as st
import pandas as pd
from database import load_dataset, replace_dataset, append_record, delete_record
from data_processing import clean_dataset


def render():
    st.title("🗂️ Dataset Management")
    st.caption("Manage, upload, add, or remove Palay and Corn production and inventory records.")

    df = load_dataset()

    tab1, tab2, tab3, tab4 = st.tabs(["📋 View & Filter Records", "➕ Add New Record", "📤 Upload CSV Dataset", "🗑️ Delete Record"])

    with tab1:
        col1, col2, col3 = st.columns(3)
        crop_filter = col1.multiselect("Filter by Crop Type", options=sorted(df["Crop_Type"].unique()), default=sorted(df["Crop_Type"].unique()))
        region_filter = col2.multiselect("Filter by Region", options=sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
        season_filter = col3.multiselect("Filter by Season", options=sorted(df["Season"].unique()), default=sorted(df["Season"].unique()))

        filtered = df[
            df["Crop_Type"].isin(crop_filter)
            & df["Region"].isin(region_filter)
            & df["Season"].isin(season_filter)
        ]
        st.write(f"Showing **{len(filtered)}** of **{len(df)}** records")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("Add New Harvest / Inventory Record")
        with st.form("add_record_form"):
            c1, c2, c3 = st.columns(3)
            rec_id = c1.text_input("Record ID", value=f"REC-{len(df)+1:04d}")
            year = c2.number_input("Year", min_value=2000, max_value=2035, value=2026)
            month = c3.number_input("Month (1-12)", min_value=1, max_value=12, value=6)

            c4, c5, c6 = st.columns(3)
            region = c4.text_input("Region", value="Negros Occidental")
            crop_type = c5.selectbox("Crop Type", ["Palay (Rice)", "Corn (Yellow)", "Corn (White)"])
            variety = c6.text_input("Variety", value="NSIC Rc 222")

            c7, c8, c9 = st.columns(3)
            season = c7.selectbox("Season", ["Wet Season", "Dry Season"])
            area_ha = c8.number_input("Area Harvested (Ha)", min_value=0.1, value=5.0, step=0.5)
            rainfall = c9.number_input("Rainfall (mm)", min_value=0.0, value=240.0, step=10.0)

            c10, c11, c12 = st.columns(3)
            temp_c = c10.number_input("Avg Temperature (°C)", min_value=10.0, max_value=45.0, value=28.5, step=0.5)
            fert_kg = c11.number_input("Fertilizer Used (Kg)", min_value=0.0, value=1200.0, step=50.0)
            yield_mt = c12.number_input("Yield (MT)", min_value=0.1, value=24.0, step=0.5)

            c13, c14 = st.columns(2)
            stock_mt = c13.number_input("Current Stock (MT)", min_value=0.0, value=15.0, step=0.5)
            price_php = c14.number_input("Farmgate Price (PHP/kg)", min_value=1.0, value=21.5, step=0.5)

            if st.form_submit_button("Save Record", type="primary"):
                y_ha = yield_mt / area_ha
                status = "High Yield" if y_ha >= 4.8 else ("Optimal" if y_ha >= 3.6 else "Low Yield")
                new_rec = {
                    "Record_ID": rec_id.strip(),
                    "Year": int(year),
                    "Month": int(month),
                    "Region": region.strip(),
                    "Crop_Type": crop_type,
                    "Variety": variety.strip(),
                    "Season": season,
                    "Area_Harvested_Ha": float(area_ha),
                    "Rainfall_mm": float(rainfall),
                    "Avg_Temp_C": float(temp_c),
                    "Fertilizer_Used_Kg": float(fert_kg),
                    "Yield_MT": float(yield_mt),
                    "Current_Stock_MT": float(stock_mt),
                    "Farmgate_Price_PHP": float(price_php),
                    "Total_Value_PHP": round(float(yield_mt) * 1000 * float(price_php), 2),
                    "Yield_Status": status,
                }
                try:
                    append_record(new_rec)
                    st.success(f"Record {rec_id} added successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not add record: {e}")

    with tab3:
        st.subheader("Upload & Replace Active Dataset (CSV)")
        st.info("Upload your own rice and corn CSV dataset. Missing values and derived columns will be automatically cleaned.")
        uploaded = st.file_uploader("Choose CSV file", type=["csv"])
        if uploaded is not None:
            try:
                raw_df = pd.read_csv(uploaded)
                cleaned_df = clean_dataset(raw_df)
                if "Record_ID" not in cleaned_df.columns:
                    cleaned_df.insert(0, "Record_ID", [f"REC-{i+1:04d}" for i in range(len(cleaned_df))])
                st.write("Preview of uploaded dataset:")
                st.dataframe(cleaned_df.head(10), use_container_width=True)
                if st.button("Confirm & Replace Database Dataset", type="primary"):
                    replace_dataset(cleaned_df)
                    st.success("Database updated with uploaded dataset!")
                    st.rerun()
            except Exception as e:
                st.error(f"Error processing CSV: {e}")

    with tab4:
        st.subheader("Remove Record by ID")
        del_id = st.selectbox("Select Record ID to Delete", options=df["Record_ID"].tolist())
        if st.button("Delete Selected Record", type="secondary"):
            delete_record(del_id)
            st.success(f"Record {del_id} deleted.")
            st.rerun()
