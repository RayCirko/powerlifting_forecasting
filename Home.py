import streamlit as st


# ---------------------------------------------------
# Page Configuration
# ---------------------------------------------------

st.set_page_config(
    page_title="Strength Performance Intelligence System",
    page_icon="🏋️",
    layout="wide"
)


# ---------------------------------------------------
# Landing Page
# ---------------------------------------------------

st.title(
    "Strength Performance Intelligence System"
)

st.write(
    """
    An interactive machine learning platform built to analyze
    and forecast powerlifting performance using historical
    OpenPowerlifting competition data.
    """
)


st.divider()


# ---------------------------------------------------
# Project Overview
# ---------------------------------------------------

st.subheader("Project Overview")


col1, col2, col3 = st.columns(3)


col1.metric(
    "Competition Records",
    "3M+"
)

col2.metric(
    "Athletes",
    "800K+"
)

col3.metric(
    "ML Model",
    "XGBoost"
)


st.divider()


# ---------------------------------------------------
# Current Capabilities
# ---------------------------------------------------

st.subheader("Current Capabilities")


st.markdown(
    """
    ### 🏋️ Athlete Analytics

    Analyze individual athlete performance history and generate
    machine learning forecasts for future competition totals.

    Current features:

    - Historical competition performance trends
    - Athlete performance summaries
    - Next competition total prediction
    - SHAP-based model explanations


    ### 📈 Machine Learning Pipeline

    The forecasting engine uses:

    - XGBoost regression
    - 9 engineered athlete performance features
    - Historical competition progression data
    - Model interpretability using SHAP


    ### 📊 Future Development

    Planned additions:

    - Model performance analysis dashboard
    - Athlete comparison tools
    - Strength progression insights
    - Training trend analysis
    """
)


st.divider()


# ---------------------------------------------------
# Model Summary
# ---------------------------------------------------

st.subheader("Forecasting Model Summary")


col1, col2, col3 = st.columns(3)


col1.metric(
    "Model Type",
    "XGBoost Regressor"
)

col2.metric(
    "Validation MAE",
    "27.1 kg"
)

col3.metric(
    "Validation R²",
    "0.92"
)


st.divider()


st.info(
    "Use the sidebar navigation to explore Athlete Analytics."
)


st.sidebar.success(
    "Select a page above to explore the platform."
)