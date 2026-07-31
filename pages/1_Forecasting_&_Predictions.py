# Imports

import streamlit as st
import pandas as pd
import joblib
import shap
import plotly.graph_objects as go

# ---------------------------------------------------
# Page Configuration
# ---------------------------------------------------

st.set_page_config(
    page_title="Strength Performance Intelligence System",
    page_icon="🏋️",
    layout="wide"
)

# ---------------------------------------------------
# Model features used for predictions & SHAP 
# ---------------------------------------------------

feature_cols = [
    "prev_total",
    "best_previous_total",
    "prev_squat",
    "prev_bench",
    "prev_deadlift",
    "competition_number",
    "years_active",
    "days_since_previous_competition",
    "prev_bodyweight"
]

# Display names for dashboard outputs
feature_display_names = {
    "prev_total": "Latest Competition Total",
    "best_previous_total": "Previous Personal Best",
    "prev_squat": "Recent Squat",
    "prev_bench": "Recent Bench",
    "prev_deadlift": "Recent Deadlift",
    "competition_number": "Competition Experience",
    "years_active": "Years Active",
    "days_since_previous_competition": "Days Since Previous Competition",
    "prev_bodyweight": "Bodyweight"
}

# ---------------------------------------------------
# Load Model Artifacts
# ---------------------------------------------------

model = joblib.load("models/xgb_powerlifting_model.pkl")
imputer = joblib.load("models/imputer.pkl")

# SHAP TreeExplainer for XGBoost model interpretability
explainer = joblib.load("models/shap_explainer.pkl")

# ---------------------------------------------------
# Load Data
# ---------------------------------------------------

data = pd.read_csv(
    "data/processed/modeling_dataset.csv",
    parse_dates=["Date"]
)

data = data.sort_values("Date")

# ---------------------------------------------------
# Helper Functions
# ---------------------------------------------------

def generate_prediction_features(athlete_history):

    athlete_history = athlete_history.sort_values("Date")

    latest_competition = athlete_history.iloc[-1]
    previous_competition = athlete_history.iloc[-2]

    features = pd.DataFrame({
        "prev_total": [latest_competition["TotalKg"]],
        "best_previous_total": [athlete_history.iloc[:-1]["TotalKg"].max()],
        "prev_squat": [latest_competition["Squat1Kg"]],
        "prev_bench": [latest_competition["Bench1Kg"]],
        "prev_deadlift": [latest_competition["Deadlift1Kg"]],
        "competition_number": [len(athlete_history)],
        "years_active": [
            (
                athlete_history["Date"].max()
                - athlete_history["Date"].min()
            ).days / 365.25
        ],
        "days_since_previous_competition": [
            (
                latest_competition["Date"]
                - previous_competition["Date"]
            ).days
        ],
        "prev_bodyweight": [latest_competition["BodyweightKg"]]
    })

    return features

# ---------------------------------------------------
# Sidebar
# ---------------------------------------------------

with st.sidebar:

    st.header("About")

    st.write("""
    This dashboard forecasts an athlete's next
    powerlifting competition total using an
    XGBoost machine learning model trained on
    historical OpenPowerlifting competition data.
    """)

    st.divider()

    st.subheader("Model")

    st.write("""
    • XGBoost Regressor

    • 9 engineered features

    • MAE: 27.1 kg

    • R²: 0.92
    """)

    st.divider()

    st.caption("Created by Ray Cirko")

# ---------------------------------------------------
# Main Dashboard
# ---------------------------------------------------

st.title("Strength Performance Intelligence System")

st.write(
    "Forecast an athlete's next competition total using historical performance data."
)

athlete_counts = data["Name"].value_counts()

athlete_list = sorted(
    athlete_counts[athlete_counts >= 5].index
)

selected_athlete = st.selectbox(
    "Select Athlete",
    athlete_list
)

athlete_history = (
    data[data["Name"] == selected_athlete]
    .sort_values("Date")
    .tail(10)
)

if len(athlete_history) < 2:
    st.warning(
        "Need at least two competitions to generate a forecast."
    )
    st.stop()

# ---------------------------------------------------
# Athlete Summary
# ---------------------------------------------------

st.subheader("Athlete Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Competitions",
    len(athlete_history)
)

col2.metric(
    "Years Active",
    f"{((athlete_history['Date'].max() - athlete_history['Date'].min()).days / 365.25):.1f}"
)

col3.metric(
    "Latest Total",
    f"{athlete_history['TotalKg'].iloc[-1]:.1f} kg"
)

col4.metric(
    "Personal Best",
    f"{athlete_history['TotalKg'].max():.1f} kg"
)

# ---------------------------------------------------
# Competition History Figure
# ---------------------------------------------------

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=athlete_history["Date"],
        y=athlete_history["TotalKg"],
        mode="lines+markers",
        name="Historical",
        hovertemplate=
            "<b>%{x|%Y-%m-%d}</b><br>"
            "Total: %{y:.1f} kg<extra></extra>"
    )
)

fig.update_layout(
    title=f"{selected_athlete} Performance History",
    xaxis_title="Competition Date",
    yaxis_title="Competition Total (kg)",
    height=450
)

# ---------------------------------------------------
# Forecast
# ---------------------------------------------------

if st.button("Generate Forecast"):

    input_data = generate_prediction_features(
        athlete_history
    )

    input_processed = imputer.transform(input_data)

    predicted_total = model.predict(input_processed)[0]

    shap_values = explainer.shap_values(input_processed)

    shap_df = pd.DataFrame({
        "Feature": feature_cols,
        "Contribution (kg)": shap_values[0]
    })

    shap_df["Absolute Impact"] = shap_df["Contribution (kg)"].abs()

    latest_total = input_data["prev_total"].iloc[0]

    change = predicted_total - latest_total

    future_date = (
        athlete_history["Date"].max()
        + pd.Timedelta(
            days=int(
                input_data[
                    "days_since_previous_competition"
                ].iloc[0]
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[future_date],
            y=[predicted_total],
            mode="markers",
            marker=dict(
                size=14,
                symbol="diamond",
                color="red"
            ),
            name="Prediction",
            hovertemplate=
                "<b>Predicted Next Competition</b><br>"
                "Date: %{x|%Y-%m-%d}<br>"
                "Total: %{y:.1f} kg<extra></extra>"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[
                athlete_history["Date"].iloc[-1],
                future_date
            ],
            y=[
                athlete_history["TotalKg"].iloc[-1],
                predicted_total
            ],
            mode="lines",
            line=dict(
                dash="dash",
                width=3
            ),
            name="Forecast"
        )
    )

    st.subheader("Forecast")

    st.metric(
        label="Predicted Next Competition",
        value=f"{predicted_total:.1f} kg",
        delta=f"{change:+.1f} kg"
    )

    # ---------------------------------------------------
    # Prediction Explanation (SHAP)
    # ---------------------------------------------------

    st.subheader("Prediction Drivers")

    shap_display = (
        shap_df
        .sort_values("Absolute Impact", ascending=False)
        .head(5)
    )

    shap_display["Feature"] = shap_display["Feature"].map(feature_display_names)

    st.dataframe(
        shap_display[["Feature", "Contribution (kg)"]],
        hide_index=True
    )

    if change > 0:
        st.caption(
            "The model predicts this athlete is likely to improve at their next competition.\n\n"
            "*Forecast assumes training conditions remain similar to the athlete's previous competition cycle.*"
        )
    else:
        st.caption(
            "The model predicts a decrease from the athlete's latest competition.\n\n"
            "*Forecast assumes training conditions remain similar to the athlete's previous competition cycle.*"
        )

# ---------------------------------------------------
# Display Figure
# ---------------------------------------------------

st.plotly_chart(
    fig,
    use_container_width=True,
    key="prediction_chart"
)