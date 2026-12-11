import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    RandomForestClassifier,
    GradientBoostingClassifier,
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
from data_processing import prepare_ml_features


REGRESSION_MODELS = {
    "Linear Regression": lambda rs: LinearRegression(),
    "Decision Tree": lambda rs: DecisionTreeRegressor(random_state=rs, max_depth=8),
    "Random Forest": lambda rs: RandomForestRegressor(n_estimators=120, random_state=rs),
    "Gradient Boosting": lambda rs: GradientBoostingRegressor(n_estimators=120, random_state=rs),
}

CLASSIFICATION_MODELS = {
    "Logistic Regression": lambda rs: LogisticRegression(max_iter=1000, random_state=rs),
    "Decision Tree": lambda rs: DecisionTreeClassifier(random_state=rs, max_depth=8),
    "Random Forest": lambda rs: RandomForestClassifier(n_estimators=120, random_state=rs),
    "Gradient Boosting": lambda rs: GradientBoostingClassifier(n_estimators=120, random_state=rs),
}


def train_and_evaluate_regression(df: pd.DataFrame, target_col: str = "Yield_MT", test_size: float = 0.2, random_state: int = 42):
    X, y, encoders, _, num_cols, cat_cols = prepare_ml_features(df, target_col)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=random_state)

    results = []
    trained_models = {}
    predictions_map = {}

    for name, builder in REGRESSION_MODELS.items():
        model = builder(random_state)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)

        results.append({
            "Model": name,
            "MAE": round(float(mae), 4),
            "RMSE": round(float(rmse), 4),
            "R2_Score": round(float(r2), 4),
        })
        trained_models[name] = model
        predictions_map[name] = pd.DataFrame({"Actual": y_test.values, "Predicted": y_pred})

    metrics_df = pd.DataFrame(results).sort_values(by="R2_Score", ascending=False).reset_index(drop=True)
    return {
        "metrics": metrics_df,
        "models": trained_models,
        "predictions": predictions_map,
        "encoders": encoders,
        "feature_columns": list(X.columns),
        "num_cols": num_cols,
        "cat_cols": cat_cols,
    }


def train_and_evaluate_classification(df: pd.DataFrame, target_col: str = "Yield_Status", test_size: float = 0.2, random_state: int = 42):
    X, y, encoders, target_encoder, num_cols, cat_cols = prepare_ml_features(df, target_col)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y if len(np.unique(y)) > 1 else None
    )

    results = []
    trained_models = {}
    confusion_matrices = {}

    for name, builder in CLASSIFICATION_MODELS.items():
        model = builder(random_state)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average="weighted", zero_division=0)
        rec = recall_score(y_test, y_pred, average="weighted", zero_division=0)
        f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

        results.append({
            "Model": name,
            "Accuracy": round(float(acc), 4),
            "Precision": round(float(prec), 4),
            "Recall": round(float(rec), 4),
            "F1_Score": round(float(f1), 4),
        })
        trained_models[name] = model
        confusion_matrices[name] = confusion_matrix(y_test, y_pred)

    metrics_df = pd.DataFrame(results).sort_values(by="F1_Score", ascending=False).reset_index(drop=True)
    return {
        "metrics": metrics_df,
        "models": trained_models,
        "confusion_matrices": confusion_matrices,
        "encoders": encoders,
        "target_encoder": target_encoder,
        "feature_columns": list(X.columns),
        "num_cols": num_cols,
        "cat_cols": cat_cols,
    }


def predict_single_input(model, input_dict: dict, feature_columns: list, encoders: dict):
    row_df = pd.DataFrame([input_dict])
    for col, le in encoders.items():
        if col in row_df.columns:
            val = str(row_df[col].iloc[0])
            if val in le.classes_:
                row_df[col] = le.transform([val])[0]
            else:
                row_df[col] = 0
    row_df = row_df[feature_columns]
    return model.predict(row_df)[0]
