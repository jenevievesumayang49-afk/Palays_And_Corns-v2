import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder


NUMERIC_FEATURES = [
    "Year",
    "Month",
    "Area_Harvested_Ha",
    "Rainfall_mm",
    "Avg_Temp_C",
    "Fertilizer_Used_Kg",
    "Farmgate_Price_PHP",
]

CATEGORICAL_FEATURES = [
    "Region",
    "Crop_Type",
    "Variety",
    "Season",
]


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df_clean = df.copy()
    df_clean = df_clean.drop_duplicates()

    for col in df_clean.columns:
        if df_clean[col].dtype in ["float64", "int64"]:
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        else:
            mode_val = df_clean[col].mode()
            df_clean[col] = df_clean[col].fillna(mode_val[0] if not mode_val.empty else "Unknown")

    if "Total_Value_PHP" not in df_clean.columns and {"Yield_MT", "Farmgate_Price_PHP"}.issubset(df_clean.columns):
        df_clean["Total_Value_PHP"] = (df_clean["Yield_MT"] * 1000 * df_clean["Farmgate_Price_PHP"]).round(2)

    if "Yield_Status" not in df_clean.columns and {"Yield_MT", "Area_Harvested_Ha"}.issubset(df_clean.columns):
        y_ha = df_clean["Yield_MT"] / df_clean["Area_Harvested_Ha"].replace(0, np.nan)
        df_clean["Yield_Status"] = np.where(
            y_ha >= 4.8, "High Yield", np.where(y_ha >= 3.6, "Optimal", "Low Yield")
        )

    return df_clean


def get_summary_kpis(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_records": 0,
            "total_yield_mt": 0.0,
            "total_stock_mt": 0.0,
            "total_value_php": 0.0,
            "avg_price_php": 0.0,
            "total_area_ha": 0.0,
        }
    return {
        "total_records": len(df),
        "total_yield_mt": float(df["Yield_MT"].sum()) if "Yield_MT" in df.columns else 0.0,
        "total_stock_mt": float(df["Current_Stock_MT"].sum()) if "Current_Stock_MT" in df.columns else 0.0,
        "total_value_php": float(df["Total_Value_PHP"].sum()) if "Total_Value_PHP" in df.columns else 0.0,
        "avg_price_php": float(df["Farmgate_Price_PHP"].mean()) if "Farmgate_Price_PHP" in df.columns else 0.0,
        "total_area_ha": float(df["Area_Harvested_Ha"].sum()) if "Area_Harvested_Ha" in df.columns else 0.0,
    }


def prepare_ml_features(df: pd.DataFrame, target_col: str):
    df_ml = clean_dataset(df)
    available_num = [c for c in NUMERIC_FEATURES if c in df_ml.columns and c != target_col]
    available_cat = [c for c in CATEGORICAL_FEATURES if c in df_ml.columns and c != target_col]

    X_raw = df_ml[available_num + available_cat].copy()
    encoders = {}
    for col in available_cat:
        le = LabelEncoder()
        X_raw[col] = le.fit_transform(X_raw[col].astype(str))
        encoders[col] = le

    y = df_ml[target_col].copy()
    target_encoder = None
    if y.dtype == "object" or str(y.dtype) == "category":
        target_encoder = LabelEncoder()
        y = target_encoder.fit_transform(y.astype(str))

    return X_raw, y, encoders, target_encoder, available_num, available_cat
