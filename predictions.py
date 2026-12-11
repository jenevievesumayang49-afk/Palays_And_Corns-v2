import streamlit as st
from database import load_dataset, get_setting
from prediction import (
    train_and_evaluate_regression,
    train_and_evaluate_classification,
    predict_single_input,
)


def render():
    st.title("🤖 Machine Learning Predictions")
    st.caption("Predict harvest yield (Regression) and yield performance tier (Classification) using trained Scikit-learn models.")

    df = load_dataset()
    if len(df) < 10:
        st.warning("At least 10 dataset records are required to train predictive models.")
        return

    test_size = float(get_setting("test_split_ratio", "0.2"))
    random_state = int(get_setting("random_state", "42"))

    mode = st.radio("Prediction Task", ["Yield Regression (Metric Tons)", "Yield Status Classification"], horizontal=True)

    if mode == "Yield Regression (Metric Tons)":
        reg_bundle = train_and_evaluate_regression(df, target_col="Yield_MT", test_size=test_size, random_state=random_state)
        st.session_state["last_reg_metrics"] = reg_bundle["metrics"]

        model_choice = st.selectbox("Select Regression Algorithm", list(reg_bundle["models"].keys()))
        model = reg_bundle["models"][model_choice]

        with st.form("reg_predict_form"):
            st.subheader("Enter Crop & Environmental Parameters")
            c1, c2, c3 = st.columns(3)
            region = c1.selectbox("Region", sorted(df["Region"].unique()))
            crop_type = c2.selectbox("Crop Type", sorted(df["Crop_Type"].unique()))
            variety = c3.selectbox("Variety", sorted(df["Variety"].unique()))

            c4, c5, c6 = st.columns(3)
            season = c4.selectbox("Season", sorted(df["Season"].unique()))
            year = c5.number_input("Year", min_value=2020, max_value=2035, value=2026)
            month = c6.number_input("Month", min_value=1, max_value=12, value=7)

            c7, c8, c9, c10 = st.columns(4)
            area_ha = c7.number_input("Area Harvested (Ha)", min_value=0.5, value=8.0, step=0.5)
            rainfall = c8.number_input("Rainfall (mm)", min_value=10.0, value=250.0, step=10.0)
            temp_c = c9.number_input("Avg Temp (°C)", min_value=15.0, max_value=45.0, value=28.0, step=0.5)
            fert_kg = c10.number_input("Fertilizer (Kg)", min_value=0.0, value=2000.0, step=50.0)

            price_php = st.number_input("Expected Farmgate Price (PHP/kg)", min_value=5.0, value=21.0, step=0.5)

            if st.form_submit_button("Predict Harvest Yield", type="primary"):
                sample = {
                    "Year": year,
                    "Month": month,
                    "Region": region,
                    "Crop_Type": crop_type,
                    "Variety": variety,
                    "Season": season,
                    "Area_Harvested_Ha": area_ha,
                    "Rainfall_mm": rainfall,
                    "Avg_Temp_C": temp_c,
                    "Fertilizer_Used_Kg": fert_kg,
                    "Farmgate_Price_PHP": price_php,
                }
                pred_yield = predict_single_input(model, sample, reg_bundle["feature_columns"], reg_bundle["encoders"])
                est_revenue = pred_yield * 1000 * price_php

                r1, r2 = st.columns(2)
                r1.success(f"### Predicted Yield ({model_choice}): **{pred_yield:,.2f} MT**")
                r2.info(f"### Estimated Gross Value: **₱{est_revenue:,.2f}**")

    else:
        if "Yield_Status" not in df.columns or df["Yield_Status"].nunique() < 2:
            st.warning("Dataset requires at least 2 distinct Yield_Status classes for classification.")
            return

        clf_bundle = train_and_evaluate_classification(df, target_col="Yield_Status", test_size=test_size, random_state=random_state)
        st.session_state["last_clf_metrics"] = clf_bundle["metrics"]

        model_choice = st.selectbox("Select Classification Algorithm", list(clf_bundle["models"].keys()))
        model = clf_bundle["models"][model_choice]

        with st.form("clf_predict_form"):
            st.subheader("Enter Parameters to Classify Yield Tier")
            c1, c2, c3 = st.columns(3)
            region = c1.selectbox("Region", sorted(df["Region"].unique()))
            crop_type = c2.selectbox("Crop Type", sorted(df["Crop_Type"].unique()))
            variety = c3.selectbox("Variety", sorted(df["Variety"].unique()))

            c4, c5, c6 = st.columns(3)
            season = c4.selectbox("Season", sorted(df["Season"].unique()))
            year = c5.number_input("Year", min_value=2020, max_value=2035, value=2026)
            month = c6.number_input("Month", min_value=1, max_value=12, value=7)

            c7, c8, c9, c10 = st.columns(4)
            area_ha = c7.number_input("Area Harvested (Ha)", min_value=0.5, value=8.0, step=0.5)
            rainfall = c8.number_input("Rainfall (mm)", min_value=10.0, value=250.0, step=10.0)
            temp_c = c9.number_input("Avg Temp (°C)", min_value=15.0, max_value=45.0, value=28.0, step=0.5)
            fert_kg = c10.number_input("Fertilizer (Kg)", min_value=0.0, value=2000.0, step=50.0)

            price_php = st.number_input("Farmgate Price (PHP/kg)", min_value=5.0, value=21.0, step=0.5)

            if st.form_submit_button("Classify Yield Tier", type="primary"):
                sample = {
                    "Year": year,
                    "Month": month,
                    "Region": region,
                    "Crop_Type": crop_type,
                    "Variety": variety,
                    "Season": season,
                    "Area_Harvested_Ha": area_ha,
                    "Rainfall_mm": rainfall,
                    "Avg_Temp_C": temp_c,
                    "Fertilizer_Used_Kg": fert_kg,
                    "Farmgate_Price_PHP": price_php,
                }
                pred_idx = int(predict_single_input(model, sample, clf_bundle["feature_columns"], clf_bundle["encoders"]))
                label = clf_bundle["target_encoder"].inverse_transform([pred_idx])[0]
                st.success(f"### Predicted Yield Classification ({model_choice}): **{label}**")
