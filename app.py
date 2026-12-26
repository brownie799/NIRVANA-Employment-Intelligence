import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="NIRVANA | Employment Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_PATH = Path("data/Unemployment in India.csv")


# ==================================================
# LOAD AND PREPARE DATA
# ==================================================

@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    df.columns = df.columns.str.strip()

    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

    df["Date"] = pd.to_datetime(
        df["Date"],
        dayfirst=True,
        errors="coerce"
    )

    numeric_columns = [
        "Estimated Unemployment Rate (%)",
        "Estimated Employed",
        "Estimated Labour Participation Rate (%)"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.drop_duplicates()

    df = df.dropna(
        subset=[
            "Region",
            "Date",
            *numeric_columns
        ]
    )

    df = df[
        df["Estimated Unemployment Rate (%)"].between(0, 100)
    ]

    df = df[
        df["Estimated Labour Participation Rate (%)"].between(0, 100)
    ]

    df["Year"] = df["Date"].dt.year

    df["Month"] = df["Date"].dt.month_name()

    df["Month_Number"] = df["Date"].dt.month

    df["Year_Month"] = df["Date"].dt.to_period("M").astype(str)

    df["COVID_Period"] = np.where(
        df["Date"] < pd.Timestamp("2020-03-01"),
        "Pre-COVID",
        "COVID Period"
    )

    return df


if not DATA_PATH.exists():

    st.error(
        "Dataset not found. Place 'Unemployment in India.csv' "
        "inside the data folder."
    )

    st.stop()


df = load_data()


# ==================================================
# CUSTOM DESIGN SYSTEM
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #F4F5F2;
}

[data-testid="stSidebar"] {
    background-color: #172B3A;
}

[data-testid="stSidebar"] * {
    color: #F4F5F2;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 43px;
    font-weight: 600;
    color: #172B3A;
}

.hero-subtitle {
    font-size: 14px;
    color: #77838B;
    margin-bottom: 24px;
}

.section-label {
    color: #B76D45;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E6E9E5;
    border-radius: 12px;
    padding: 22px;
    min-height: 125px;
}

.metric-label {
    color: #879199;
    font-size: 12px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.metric-value {
    color: #172B3A;
    font-size: 29px;
    font-weight: 700;
    margin-top: 10px;
}

.metric-note {
    color: #879199;
    font-size: 11px;
    margin-top: 5px;
}

.insight-card {
    background: #FFFFFF;
    border-left: 4px solid #B76D45;
    padding: 18px;
    border-radius: 8px;
    margin-bottom: 12px;
}

div.stButton > button {
    background: #244B55;
    color: white;
    border: none;
    border-radius: 7px;
}

h1, h2, h3 {
    color: #172B3A;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# REUSABLE COMPONENTS
# ==================================================

def header(title, subtitle):

    st.markdown(
        f"<div class='hero-title'>{title}</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        f"<div class='hero-subtitle'>{subtitle}</div>",
        unsafe_allow_html=True
    )


def metric_card(label, value, note=""):

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def chart_layout(fig, height=400):

    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="DM Sans",
            color="#34444D"
        ),
        margin=dict(
            l=20,
            r=20,
            t=45,
            b=30
        ),
        legend_title_text=""
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#E9ECE8",
        zeroline=False
    )

    return fig


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 0;">
        <div style="font-size:27px;font-weight:700;">
            NIRVANA
        </div>
        <div style="font-size:10px;letter-spacing:2px;">
            EMPLOYMENT INTELLIGENCE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("RESEARCH WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "National Overview",
            "Regional Analysis",
            "Time Intelligence",
            "COVID-19 Impact",
            "Data Insights"
        ]
    )

    st.divider()

    st.caption("DATASET INFORMATION")

    st.write(f"Records: {len(df):,}")

    st.write(
        f"Regions: {df['Region'].nunique()}"
    )

    st.write(
        f"Period: {df['Date'].min():%b %Y} – "
        f"{df['Date'].max():%b %Y}"
    )

    st.divider()

    st.caption("DATA SOURCE")

    st.write("Unemployment in India")

    st.caption("Research dashboard | Python & Streamlit")


# ==================================================
# GLOBAL FILTERS
# ==================================================

st.markdown(
    "<div class='section-label'>DATA EXPLORATION</div>",
    unsafe_allow_html=True
)

available_regions = sorted(df["Region"].unique())

selected_regions = st.multiselect(
    "Select regions",
    available_regions,
    default=available_regions
)

filtered = df[
    df["Region"].isin(selected_regions)
].copy()

if filtered.empty:

    st.warning("Select at least one region.")

    st.stop()


# ==================================================
# PAGE 1: NATIONAL OVERVIEW
# ==================================================

if page == "National Overview":

    header(
        "The Employment Landscape",
        "A statistical overview of unemployment patterns across Indian regions."
    )

    average_rate = filtered[
        "Estimated Unemployment Rate (%)"
    ].mean()

    average_employment = filtered[
        "Estimated Employed"
    ].mean()

    average_participation = filtered[
        "Estimated Labour Participation Rate (%)"
    ].mean()

    highest_rate = filtered[
        "Estimated Unemployment Rate (%)"
    ].max()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Average Unemployment",
            f"{average_rate:.2f}%",
            "Selected observations"
        )

    with c2:
        metric_card(
            "Average Employment",
            f"{average_employment / 1_000_000:.2f}M",
            "Estimated employed people"
        )

    with c3:
        metric_card(
            "Labour Participation",
            f"{average_participation:.2f}%",
            "Average participation rate"
        )

    with c4:
        metric_card(
            "Highest Observation",
            f"{highest_rate:.2f}%",
            "Maximum recorded rate"
        )

    st.write("")

    st.subheader("Unemployment trend over time")

    monthly = (
        filtered.groupby("Year_Month")
        ["Estimated Unemployment Rate (%)"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        monthly,
        x="Year_Month",
        y="Estimated Unemployment Rate (%)",
        markers=True,
        labels={
            "Year_Month": "Month",
            "Estimated Unemployment Rate (%)": "Unemployment (%)"
        }
    )

    fig.update_traces(
        line=dict(
            color="#244B55",
            width=3
        ),
        marker=dict(size=7)
    )

    st.plotly_chart(
        chart_layout(fig, 430),
        use_container_width=True
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Regional unemployment distribution")

        region_avg = (
            filtered.groupby("Region")
            ["Estimated Unemployment Rate (%)"]
            .mean()
            .reset_index()
            .sort_values(
                "Estimated Unemployment Rate (%)",
                ascending=False
            )
        )

        fig = px.bar(
            region_avg.head(10),
            x="Estimated Unemployment Rate (%)",
            y="Region",
            orientation="h",
            color="Estimated Unemployment Rate (%)",
            color_continuous_scale=["#B9D4CE", "#244B55"]
        )

        fig.update_layout(
            yaxis=dict(
                categoryorder="total ascending"
            ),
            coloraxis_showscale=False
        )

        st.plotly_chart(
            chart_layout(fig, 420),
            use_container_width=True
        )

    with right:

        st.subheader("Employment indicators")

        indicators = filtered[
            [
                "Estimated Unemployment Rate (%)",
                "Estimated Labour Participation Rate (%)"
            ]
        ].mean().reset_index()

        indicators.columns = [
            "Indicator",
            "Average"
        ]

        fig = px.bar(
            indicators,
            x="Indicator",
            y="Average",
            color="Indicator",
            color_discrete_sequence=[
                "#244B55",
                "#B76D45"
            ]
        )

        fig.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            chart_layout(fig, 420),
            use_container_width=True
        )


# ==================================================
# PAGE 2: REGIONAL ANALYSIS
# ==================================================

elif page == "Regional Analysis":

    header(
        "Regional Employment Patterns",
        "Compare unemployment levels across states and regions."
    )

    region_stats = (
        filtered.groupby("Region")
        .agg(
            Average_Unemployment=(
                "Estimated Unemployment Rate (%)",
                "mean"
            ),
            Average_Employment=(
                "Estimated Employed",
                "mean"
            ),
            Average_Participation=(
                "Estimated Labour Participation Rate (%)",
                "mean"
            )
        )
        .reset_index()
        .sort_values(
            "Average_Unemployment",
            ascending=False
        )
    )

    st.subheader("State-wise unemployment ranking")

    fig = px.bar(
        region_stats.head(10),
        x="Average_Unemployment",
        y="Region",
        orientation="h",
        text="Average_Unemployment",
        color="Average_Unemployment",
        color_continuous_scale="Teal"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        yaxis=dict(
            categoryorder="total ascending"
        ),
        coloraxis_showscale=False
    )

    st.plotly_chart(
        chart_layout(fig, 480),
        use_container_width=True
    )

    st.divider()

    st.subheader("Regional performance table")

    st.dataframe(
        region_stats.style.format({
            "Average_Unemployment": "{:.2f}%",
            "Average_Employment": "{:,.0f}",
            "Average_Participation": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download regional analysis",
        region_stats.to_csv(index=False),
        file_name="regional_analysis.csv",
        mime="text/csv"
    )


# ==================================================
# PAGE 3: TIME INTELLIGENCE
# ==================================================

elif page == "Time Intelligence":

    header(
        "Time-Series Intelligence",
        "Understand how unemployment changed across different months and regions."
    )

    selected_states = st.multiselect(
        "Compare states",
        sorted(filtered["Region"].unique()),
        default=list(
            filtered["Region"].unique()[:3]
        )
    )

    state_data = filtered[
        filtered["Region"].isin(selected_states)
    ]

    if not state_data.empty:

        trend = (
            state_data.groupby(
                ["Year_Month", "Region"]
            )["Estimated Unemployment Rate (%)"]
            .mean()
            .reset_index()
        )

        fig = px.line(
            trend,
            x="Year_Month",
            y="Estimated Unemployment Rate (%)",
            color="Region",
            markers=True,
            labels={
                "Year_Month": "Month",
                "Estimated Unemployment Rate (%)": "Unemployment (%)"
            }
        )

        st.plotly_chart(
            chart_layout(fig, 480),
            use_container_width=True
        )

    st.divider()

    st.subheader("Average unemployment by month")

    month_order = [
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ]

    monthly = (
        filtered.groupby("Month")
        ["Estimated Unemployment Rate (%)"]
        .mean()
        .reindex(month_order)
        .dropna()
        .reset_index()
    )

    fig = px.bar(
        monthly,
        x="Month",
        y="Estimated Unemployment Rate (%)",
        color="Estimated Unemployment Rate (%)",
        color_continuous_scale="Teal"
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    st.plotly_chart(
        chart_layout(fig, 400),
        use_container_width=True
    )


# ==================================================
# PAGE 4: COVID-19 IMPACT
# ==================================================

elif page == "COVID-19 Impact":

    header(
        "The COVID-19 Employment Shock",
        "Compare unemployment levels before and during the initial COVID-19 period."
    )

    pre_covid = filtered[
        filtered["Date"] < "2020-03-01"
    ]

    covid_period = filtered[
        filtered["Date"] >= "2020-03-01"
    ]

    if pre_covid.empty or covid_period.empty:

        st.warning(
            "The selected data must include both pre-COVID "
            "and COVID-period observations."
        )

        st.stop()

    pre_mean = pre_covid[
        "Estimated Unemployment Rate (%)"
    ].mean()

    covid_mean = covid_period[
        "Estimated Unemployment Rate (%)"
    ].mean()

    difference = covid_mean - pre_mean

    percentage_change = (
        difference / pre_mean * 100
        if pre_mean != 0 else np.nan
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        metric_card(
            "Pre-COVID Average",
            f"{pre_mean:.2f}%",
            "Before March 2020"
        )

    with c2:

        metric_card(
            "COVID-Period Average",
            f"{covid_mean:.2f}%",
            "March 2020 onwards"
        )

    with c3:

        metric_card(
            "Percentage Change",
            f"{percentage_change:+.2f}%",
            "Relative change in average rate"
        )

    st.write("")

    st.subheader("Before and during COVID-19")

    comparison = pd.DataFrame({
        "Period": [
            "Pre-COVID",
            "COVID Period"
        ],
        "Average Unemployment": [
            pre_mean,
            covid_mean
        ]
    })

    fig = px.bar(
        comparison,
        x="Period",
        y="Average Unemployment",
        color="Period",
        text="Average Unemployment",
        color_discrete_map={
            "Pre-COVID": "#789A91",
            "COVID Period": "#C7794D"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        chart_layout(fig, 390),
        use_container_width=True
    )

    st.divider()

    st.subheader("Monthly unemployment around the lockdown")

    monthly = (
        filtered.groupby("Year_Month")
        ["Estimated Unemployment Rate (%)"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        monthly,
        x="Year_Month",
        y="Estimated Unemployment Rate (%)",
        markers=True
    )

    fig.add_vline(
        x="2020-03",
        line_dash="dash",
        line_color="#C7794D",
        annotation_text="COVID-19 period"
    )

    fig.update_traces(
        line=dict(
            color="#244B55",
            width=3
        )
    )

    st.plotly_chart(
        chart_layout(fig, 420),
        use_container_width=True
    )

    st.info(
        "Interpretation: March 2020 is used as a monthly "
        "proxy for the beginning of the COVID-19 period. "
        "This comparison is descriptive and does not prove "
        "that COVID-19 alone caused the entire observed change."
    )


# ==================================================
# PAGE 5: DATA INSIGHTS
# ==================================================

elif page == "Data Insights":

    header(
        "Research Findings & Data Relationships",
        "Explore statistical relationships and the patterns behind the numbers."
    )

    numeric_columns = [
        "Estimated Unemployment Rate (%)",
        "Estimated Employed",
        "Estimated Labour Participation Rate (%)"
    ]

    st.subheader("Correlation analysis")

    correlation = filtered[
        numeric_columns
    ].corr()

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto"
    )

    st.plotly_chart(
        chart_layout(fig, 450),
        use_container_width=True
    )

    st.divider()

    st.subheader("Unemployment vs labour participation")

    fig = px.scatter(
        filtered,
        x="Estimated Labour Participation Rate (%)",
        y="Estimated Unemployment Rate (%)",
        color="Region",
        hover_data=["Date", "Estimated Employed"],
        opacity=0.75
    )

    st.plotly_chart(
        chart_layout(fig, 480),
        use_container_width=True
    )

    st.divider()

    st.subheader("What the data tells us")

    overall = filtered[
        "Estimated Unemployment Rate (%)"
    ].mean()

    highest_region = (
        filtered.groupby("Region")
        ["Estimated Unemployment Rate (%)"]
        .mean()
        .idxmax()
    )

    lowest_region = (
        filtered.groupby("Region")
        ["Estimated Unemployment Rate (%)"]
        .mean()
        .idxmin()
    )

    st.markdown(f"""
    <div class="insight-card">
        <b>01 — Overall unemployment</b><br>
        The average unemployment rate across the selected
        observations is {overall:.2f}%.
    </div>

    <div class="insight-card">
        <b>02 — Highest regional average</b><br>
        {highest_region} has the highest average unemployment
        rate among the selected regions.
    </div>

    <div class="insight-card">
        <b>03 — Lowest regional average</b><br>
        {lowest_region} has the lowest average unemployment
        rate among the selected regions.
    </div>

    <div class="insight-card">
        <b>04 — Understanding correlation</b><br>
        Correlation indicates how two numerical variables
        move together. It does not establish causation.
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.subheader("Download the cleaned dataset")

    st.download_button(
        "Export cleaned data as CSV",
        filtered.to_csv(index=False),
        file_name="nirvana_cleaned_data.csv",
        mime="text/csv"
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#879199;
    padding:20px;
    font-size:12px;
">
    NIRVANA — EMPLOYMENT INTELLIGENCE
    <br>
    An independent data analysis project
    <br>
    Python · Pandas · Plotly · Streamlit
</div>
""", unsafe_allow_html=True)