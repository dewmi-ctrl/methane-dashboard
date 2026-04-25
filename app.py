import streamlit as st
import pandas as pd
import plotly.express as px

# Page setup
st.set_page_config(page_title="Methane Emissions Dashboard", layout="wide")

# Load dataset
df = pd.read_csv("clean_methane.csv")

# Clean country names
df["Country Name"] = df["Country Name"].astype(str).str.strip()

# Remove non-country / grouped entries
df = df[~df["Country Name"].str.contains(
    "Euro|World|OECD|Union|income|countries|area|IBRD|IDA|Africa|Asia|Europe",
    case=False,
    na=False
)]

# Title
st.title("Global Methane Emissions Dashboard")
st.markdown("#### Interactive analysis using World Bank data (2000–2023)")

st.write(
    "This dashboard analyses methane emissions by country using World Bank data. "
    "Users can explore country-level trends, compare countries, and identify the highest methane-emitting countries."
)

# KPI cards
col1, col2, col3 = st.columns(3)
col1.metric("Total Countries", df["Country Name"].nunique())
col2.metric(" Highest Emission", round(df["Methane"].max(), 2))
col3.metric(" Lowest Emission", round(df["Methane"].min(), 2))

# Sidebar filters
st.sidebar.header("Filters")

country = st.sidebar.selectbox(
    "Select Country",
    sorted(df["Country Name"].unique())
)

year_range = st.sidebar.slider(
    "Select Year Range",
    int(df["Year"].min()),
    int(df["Year"].max()),
    (int(df["Year"].min()), int(df["Year"].max()))
)

st.sidebar.subheader("Compare Countries")

compare_countries = st.sidebar.multiselect(
    "Select Countries to Compare",
    sorted(df["Country Name"].unique()),
    default=["China", "India", "United States"]
)

# Filter selected country data
filtered = df[
    (df["Country Name"] == country) &
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1])
]

# CHART 1: Selected country trend
st.subheader(f"Chart 1: Methane Emissions Trend - {country}")

fig_line = px.line(
    filtered,
    x="Year",
    y="Methane",
    markers=True,
    title=f"Methane Emissions Trend in {country}",
    labels={"Methane": "Methane Emissions", "Year": "Year"}
)

st.plotly_chart(fig_line, use_container_width=True)

# CHART 2: Global trend
st.subheader("Chart 2: Global Methane Emissions Trend")

global_trend = (
    df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])]
    .groupby("Year")["Methane"]
    .mean()
    .reset_index()
)

fig_global = px.line(
    global_trend,
    x="Year",
    y="Methane",
    markers=True,
    title="Global Average Methane Emissions Over Time",
    labels={"Methane": "Average Methane Emissions", "Year": "Year"}
)

st.plotly_chart(fig_global, use_container_width=True)

# CHART 3: Country comparison
st.subheader(" Chart 3: Country Comparison")

compare_df = df[
    (df["Country Name"].isin(compare_countries)) &
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1])
]

fig_compare = px.line(
    compare_df,
    x="Year",
    y="Methane",
    color="Country Name",
    markers=True,
    title="Comparison of Methane Emissions",
    labels={"Methane": "Methane Emissions", "Country Name": "Country"}
)

st.plotly_chart(fig_compare, use_container_width=True)

# CHART 4: Top 10 countries
st.subheader("🏆 Chart 4: Top 10 Countries by Average Methane Emissions")

top10 = (
    df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])]
    .groupby("Country Name")["Methane"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig_bar = px.bar(
    top10,
    x="Country Name",
    y="Methane",
    text=top10["Methane"].round(1),
    title="Top 10 Countries by Average Methane Emissions",
    labels={"Methane": "Average Methane Emissions", "Country Name": "Country"}
)

fig_bar.update_traces(textposition="outside")
fig_bar.update_layout(xaxis_tickangle=-30)

st.plotly_chart(fig_bar, use_container_width=True)

# CHART 5: Distribution
st.subheader(" Chart 5: Distribution of Methane Emissions")

fig_hist = px.histogram(
    df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])],
    x="Methane",
    nbins=50,
    title="Distribution of Methane Emissions",
    labels={"Methane": "Methane Emissions"}
)

st.plotly_chart(fig_hist, use_container_width=True)

# CHART 6: Heatmap
st.subheader("Chart 6 : Emissions Heatmap for Top 5 Countries")

top_countries = (
    df.groupby("Country Name")["Methane"]
    .mean()
    .sort_values(ascending=False)
    .head(5)
    .index
)

heat_df = df[
    (df["Country Name"].isin(top_countries)) &
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1])
]

pivot_df = heat_df.pivot(index="Country Name", columns="Year", values="Methane")

fig_heat = px.imshow(
    pivot_df,
    aspect="auto",
    title="Heatmap of Methane Emissions for Top 5 Countries",
    labels=dict(x="Year", y="Country", color="Methane")
)

st.plotly_chart(fig_heat, use_container_width=True)

# Insights
st.markdown("""
### Key Insights
- China, United States, and India are among the highest methane-emitting countries.
- Methane emissions vary significantly between countries.
- The country comparison chart helps users compare emissions between selected countries.
- The distribution chart shows that most countries have lower emission values, while a few countries have very high emissions.
- The heatmap highlights how methane emissions change over time for the highest-emitting countries.
""")

# Dataset summary
st.subheader(" Dataset Summary")
st.write(f"The cleaned dataset contains **{df.shape[0]} rows** and **{df.shape[1]} columns**.")
st.write(f"The dataset covers **{df['Country Name'].nunique()} countries** from **{df['Year'].min()} to {df['Year'].max()}**.")

# Footer
st.markdown("---")
st.markdown("Data Source: World Bank Open Data")
st.markdown("Built using Streamlit, Pandas, and Plotly")
st.markdown(" Developed for 5DATA004C Data Science Project Lifecycle Coursework")
