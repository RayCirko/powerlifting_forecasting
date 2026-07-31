# Imports

import pandas as pd
import plotly.express as px
import streamlit as st


# ---------------------------------------------------
# Page Configuration
# ---------------------------------------------------

st.set_page_config(
    page_title="Athlete Analytics",
    page_icon="🏋️",
    layout="wide"
)


# ---------------------------------------------------
# Load Data
# ---------------------------------------------------

@st.cache_data
def load_data():
    data = pd.read_csv(
        "data/processed/modeling_dataset.csv",
        parse_dates=["Date"]
    )

    return data.sort_values("Date")


data = load_data()


# ---------------------------------------------------
# Helper Functions
# ---------------------------------------------------

def format_kg(value):
    if pd.isna(value):
        return "N/A"

    return f"{value:.1f} kg"


def format_value(value, suffix="", decimals=1):
    if pd.isna(value):
        return "N/A"

    return f"{value:.{decimals}f}{suffix}"


def mode_or_unknown(series):
    valid_values = series.dropna()

    if valid_values.empty:
        return "Unknown"

    return valid_values.mode().iloc[0]


def count_unique(series):
    return series.dropna().nunique()


# ---------------------------------------------------
# Page Title
# ---------------------------------------------------

st.title("Athlete Analytics")

st.write(
    """
    Review an athlete's competition background and lift profile using
    clear, descriptive performance analytics.
    """
)


# ---------------------------------------------------
# Sidebar
# ---------------------------------------------------

athlete_counts = data["Name"].value_counts()
athlete_list = sorted(athlete_counts[athlete_counts >= 5].index)

with st.sidebar:
    st.header("Athlete Filters")

    selected_athlete = st.selectbox(
        "Select Athlete",
        athlete_list
    )

    st.divider()

    st.caption(
        "Athletes shown here have at least five modeled competition records."
    )


# ---------------------------------------------------
# Athlete Data
# ---------------------------------------------------

athlete_history = (
    data[data["Name"] == selected_athlete]
    .sort_values("Date")
    .copy()
)

athlete_history["Competition"] = range(1, len(athlete_history) + 1)
athlete_history["Total Change"] = athlete_history["TotalKg"].diff()
athlete_history["Days Since Previous Meet"] = (
    athlete_history["Date"].diff().dt.days
)

latest_comp = athlete_history.iloc[-1]
first_comp = athlete_history.iloc[0]

career_length = (
    athlete_history["Date"].max()
    - athlete_history["Date"].min()
).days / 365.25

measured_changes = athlete_history["Total Change"].notna().sum()
improved_meets = (athlete_history["Total Change"] > 0).sum()
improvement_rate = improved_meets / measured_changes if measured_changes else 0


# ---------------------------------------------------
# Athlete Snapshot
# ---------------------------------------------------

st.subheader("Athlete Snapshot")

profile_col1, profile_col2, profile_col3, profile_col4 = st.columns(4)

profile_col1.metric("Sex", latest_comp["Sex"])
profile_col2.metric("Country", latest_comp["Country"])
profile_col3.metric("Primary Equipment", mode_or_unknown(athlete_history["Equipment"]))
profile_col4.metric("Primary Event", mode_or_unknown(athlete_history["Event"]))

context_col1, context_col2, context_col3, context_col4 = st.columns(4)

context_col1.metric("Competition Records", len(athlete_history))
context_col2.metric("Career Span", f"{career_length:.1f} years")
context_col3.metric("Latest Weight Class", str(latest_comp["WeightClassKg"]))
context_col4.metric("Most Common Federation", mode_or_unknown(athlete_history["Federation"]))

date_col1, date_col2, date_col3, date_col4 = st.columns(4)

date_col1.metric("First Meet", first_comp["Date"].strftime("%Y-%m-%d"))
date_col2.metric("Most Recent Meet", latest_comp["Date"].strftime("%Y-%m-%d"))
date_col3.metric(
    "Average Time Between Meets",
    format_value(athlete_history["Days Since Previous Meet"].mean(), " days", 0)
)
date_col4.metric("Meet Countries", count_unique(athlete_history["MeetCountry"]))


# ---------------------------------------------------
# Lift Profile
# ---------------------------------------------------

st.subheader("Lift Profile")

lift_cols = [
    "Best3SquatKg",
    "Best3BenchKg",
    "Best3DeadliftKg"
]

lift_labels = {
    "Best3SquatKg": "Squat",
    "Best3BenchKg": "Bench",
    "Best3DeadliftKg": "Deadlift"
}

lift_history = athlete_history[
    ["Date", "Competition"] + lift_cols
].melt(
    id_vars=["Date", "Competition"],
    value_vars=lift_cols,
    var_name="Lift",
    value_name="WeightKg"
)

lift_history["Lift"] = lift_history["Lift"].map(lift_labels)
lift_history = lift_history.dropna(subset=["WeightKg"])

best_lifts = pd.Series({
    "Squat": athlete_history["Best3SquatKg"].max(),
    "Bench": athlete_history["Best3BenchKg"].max(),
    "Deadlift": athlete_history["Best3DeadliftKg"].max()
}).dropna()

latest_lifts = pd.Series({
    "Squat": latest_comp["Best3SquatKg"],
    "Bench": latest_comp["Best3BenchKg"],
    "Deadlift": latest_comp["Best3DeadliftKg"]
}).dropna()

lift_metric1, lift_metric2, lift_metric3, lift_metric4 = st.columns(4)

lift_metric1.metric("Best Squat", format_kg(best_lifts.get("Squat")))
lift_metric2.metric("Best Bench", format_kg(best_lifts.get("Bench")))
lift_metric3.metric("Best Deadlift", format_kg(best_lifts.get("Deadlift")))

if latest_lifts.empty:
    lift_metric4.metric("Current Strongest Lift", "N/A")
else:
    lift_metric4.metric("Current Strongest Lift", latest_lifts.idxmax())

chart_col1, chart_col2 = st.columns([2, 1])

with chart_col1:
    if lift_history.empty:
        st.info("Lift-level history is not available for this athlete.")
    else:
        lift_fig = px.line(
            lift_history,
            x="Date",
            y="WeightKg",
            color="Lift",
            markers=True,
            title=f"{selected_athlete} Lift Development",
            labels={
                "Date": "Competition Date",
                "WeightKg": "Lift (kg)"
            },
            color_discrete_sequence=["#2A9D8F", "#E76F51", "#264653"]
        )

        lift_fig.update_layout(
            height=430,
            legend_title_text="Lift",
            margin=dict(l=20, r=20, t=60, b=20)
        )

        st.plotly_chart(
            lift_fig,
            use_container_width=True,
            key="athlete_lift_development"
        )

with chart_col2:
    if latest_lifts.empty:
        st.info("Latest lift breakdown is not available.")
    else:
        lift_mix = (
            latest_lifts
            .reset_index()
            .rename(columns={"index": "Lift", 0: "WeightKg"})
        )

        composition_fig = px.bar(
            lift_mix,
            x="Lift",
            y="WeightKg",
            title="Latest Meet Lifts",
            text_auto=".1f",
            labels={"WeightKg": "Lift (kg)"},
            color="Lift",
            color_discrete_sequence=["#2A9D8F", "#E76F51", "#264653"]
        )

        composition_fig.update_layout(
            height=430,
            showlegend=False,
            margin=dict(l=20, r=20, t=60, b=20)
        )

        st.plotly_chart(
            composition_fig,
            use_container_width=True,
            key="latest_meet_lifts"
        )


# ---------------------------------------------------
# Competition Summary
# ---------------------------------------------------

st.subheader("Competition Summary")

summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)

summary_col1.metric("Improved Meets", f"{improved_meets} of {measured_changes}")
summary_col2.metric("Improvement Rate", f"{improvement_rate:.0%}")
summary_col3.metric(
    "Largest Single-Meet Increase",
    format_kg(athlete_history["Total Change"].max())
)
summary_col4.metric("Federations", count_unique(athlete_history["Federation"]))


# ---------------------------------------------------
# Competition Records
# ---------------------------------------------------

st.subheader("Competition Records")

display_columns = [
    "Date",
    "MeetName",
    "MeetCountry",
    "Federation",
    "Equipment",
    "WeightClassKg",
    "BodyweightKg",
    "Best3SquatKg",
    "Best3BenchKg",
    "Best3DeadliftKg",
    "TotalKg",
    "Place"
]

competition_table = athlete_history[display_columns].copy()
competition_table["Date"] = competition_table["Date"].dt.strftime("%Y-%m-%d")

st.dataframe(
    competition_table,
    use_container_width=True,
    hide_index=True,
    column_config={
        "MeetName": "Meet",
        "MeetCountry": "Meet Country",
        "WeightClassKg": "Weight Class",
        "BodyweightKg": st.column_config.NumberColumn(
            "Bodyweight",
            format="%.1f kg"
        ),
        "Best3SquatKg": st.column_config.NumberColumn(
            "Squat",
            format="%.1f kg"
        ),
        "Best3BenchKg": st.column_config.NumberColumn(
            "Bench",
            format="%.1f kg"
        ),
        "Best3DeadliftKg": st.column_config.NumberColumn(
            "Deadlift",
            format="%.1f kg"
        ),
        "TotalKg": st.column_config.NumberColumn(
            "Total",
            format="%.1f kg"
        )
    }
)
