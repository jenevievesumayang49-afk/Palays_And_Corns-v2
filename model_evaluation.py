import streamlit as st
import plotly.express as px
from database import load_dataset, get_setting
from prediction import train_and_evaluate_regression, train_and_evaluate_classification


def render():
    st.title("🧪 Model Evaluation & Benchmarking")
    st.caption("Compare Linear Regression, Decision Tree, Random Forest, and Gradient Boosting performance on your active dataset.")

    df = load_dataset()
    if len(df) < 10:
        st.warning("At least 10 dataset records are required to evaluate models.")
        return

    test_size = float(get_setting("test_split_ratio", "0.2"))
    random_state = int(get_setting("random_state", "42"))

    tab1, tab2 = st.tabs(["📉 Regression Models (Yield_MT)", "🎯 Classification Models (Yield_Status)"])

    with tab1:
        reg_bundle = train_and_evaluate_regression(df, target_col="Yield_MT", test_size=test_size, random_state=random_state)
        metrics_df = reg_bundle["metrics"]
        st.session_state["last_reg_metrics"] = metrics_df

        st.subheader("Regression Performance Metrics")
        st.dataframe(metrics_df, use_container_width=True, hide_index=True)

        col1, col2 = st.columns(2)
        with col1:
            fig_r2 = px.bar(
                metrics_df,
                x="Model",
                y="R2_Score",
                color="Model",
                title="R² Score Comparison (Higher is Better)",
                color_discrete_sequence=["#1B4332", "#2D6A4F", "#40916C", "#74C69D"],
            )
            fig_r2.update_layout(template="plotly_white", showlegend=False)
            st.plotly_chart(fig_r2, use_container_width=True)

        with col2:
            sel_model = st.selectbox("Inspect Actual vs. Predicted Scatter", metrics_df["Model"].tolist())
            pred_df = reg_bundle["predictions"][sel_model]
            fig_scatter = px.scatter(
                pred_df,
                x="Actual",
                y="Predicted",
                title=f"Actual vs. Predicted Yield — {sel_model}",
                color_discrete_sequence=["#2D6A4F"],
            )
            fig_scatter.add_shape(
                type="line",
                x0=pred_df["Actual"].min(),
                y0=pred_df["Actual"].min(),
                x1=pred_df["Actual"].max(),
                y1=pred_df["Actual"].max(),
                line=dict(color="red", dash="dash"),
            )
            fig_scatter.update_layout(template="plotly_white")
            st.plotly_chart(fig_scatter, use_container_width=True)

    with tab2:
        if "Yield_Status" not in df.columns or df["Yield_Status"].nunique() < 2:
            st.info("Classification evaluation requires at least 2 distinct Yield_Status categories.")
            return

        clf_bundle = train_and_evaluate_classification(df, target_col="Yield_Status", test_size=test_size, random_state=random_state)
        clf_metrics = clf_bundle["metrics"]
        st.session_state["last_clf_metrics"] = clf_metrics

        st.subheader("Classification Performance Metrics")
        st.dataframe(clf_metrics, use_container_width=True, hide_index=True)

        col1, col2 = st.columns(2)
        with col1:
            fig_acc = px.bar(
                clf_metrics,
                x="Model",
                y=["Accuracy", "Precision", "Recall", "F1_Score"],
                barmode="group",
                title="Classification Metrics Comparison",
                color_discrete_sequence=["#1B4332", "#40916C", "#D4A373", "#E9C46A"],
            )
            fig_acc.update_layout(template="plotly_white")
            st.plotly_chart(fig_acc, use_container_width=True)

        with col2:
            sel_clf = st.selectbox("Inspect Confusion Matrix", clf_metrics["Model"].tolist())
            cm = clf_bundle["confusion_matrices"][sel_clf]
            labels = list(clf_bundle["target_encoder"].classes_)
            fig_cm = px.imshow(
                cm,
                x=labels,
                y=labels,
                text_auto=True,
                color_continuous_scale="Greens",
                title=f"Confusion Matrix — {sel_clf}",
                labels=dict(x="Predicted", y="Actual", color="Count"),
            )
            fig_cm.update_layout(template="plotly_white")
            st.plotly_chart(fig_cm, use_container_width=True)
