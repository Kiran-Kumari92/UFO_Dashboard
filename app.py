import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="UFO Sightings Dashboard", page_icon="🛸", layout="wide")

THEME = "plotly_dark"
GREEN = "#00ff9c"


@st.cache_data
def load_data():
    df = pd.read_csv("nuforc_data.csv")
    rows_start = len(df)

    df = df.drop(columns=["Unnamed: 0", "Reported"], errors="ignore")
    df = df.dropna(how="all")
    rows_after_empty = len(df)

    df = df.drop_duplicates()
    rows_after_dups = len(df)

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"])
    rows_after_date = len(df)

    df = df[df["Date"].dt.year >= 1900]
    rows_after_year = len(df)

    df["Media"] = df["Media"].fillna("N")
    df["Explanation"] = df["Explanation"].fillna("No explanation")
    df["Shape"] = df["Shape"].fillna("Unknown")
    df["City"] = df["City"].fillna("Unknown")
    df["State"] = df["State"].fillna("Unknown")

    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month_name()
    df["Hour"] = df["Date"].dt.hour
    df["Summary_Length"] = df["Summary"].str.len()

    cleaning_log = pd.DataFrame({
        "Step": ["Start", "Remove empty rows", "Remove repeated rows", "Remove missing dates", "Remove impossible year (before 1900)"],
        "Rows removed": [0, rows_start - rows_after_empty, rows_after_empty - rows_after_dups,
                         rows_after_dups - rows_after_date, rows_after_date - rows_after_year],
        "Rows left": [rows_start, rows_after_empty, rows_after_dups, rows_after_date, rows_after_year]
    })
    return df, cleaning_log


df, cleaning_log = load_data()

st.title("🛸 UFO Sightings Dashboard")
st.write("Exploring UFO sighting reports from the NUFORC database.")

# ---------- Sidebar filters ----------
st.sidebar.header("🔎 Filters")

year_min = int(df["Year"].min())
year_max = int(df["Year"].max())
year_range = st.sidebar.slider("Year of sighting", year_min, year_max, (year_min, year_max))

all_shapes = sorted(df["Shape"].unique())
shape_choice = st.sidebar.multiselect("UFO shape", all_shapes, default=all_shapes)

all_countries = sorted(df["Country"].unique())
country_choice = st.sidebar.multiselect("Country", all_countries, default=all_countries)

fdf = df[
    (df["Year"] >= year_range[0])
    & (df["Year"] <= year_range[1])
    & df["Shape"].isin(shape_choice)
    & df["Country"].isin(country_choice)
]

if fdf.empty:
    st.warning("No sightings match these filters. Please select at least one option in each filter.")
    st.stop()

# ---------- Key numbers ----------
total_sightings = len(fdf)
top_shape = fdf["Shape"].value_counts().index[0]
num_countries = fdf["Country"].nunique()
media_share = (fdf["Media"] == "Y").mean() * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("👽 Total Sightings", f"{total_sightings:,}", border=True)
c2.metric("🔺 Most Common Shape", top_shape, border=True)
c3.metric("🌍 Countries", num_countries, border=True)
c4.metric("📷 With Photo/Video", f"{media_share:.1f}%", border=True)

st.divider()

# ---------- Tabs ----------
# A list of months in calendar order, so the month chart is not sorted alphabetically
months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

tab1, tab2, tab3 = st.tabs(["📊 Overview", "🔗 Relationships", "📝 Findings & Data"])

# =====================================================
# TAB 1: OVERVIEW (looking at one column at a time)
# =====================================================
with tab1:
    st.subheader("When and what are people seeing?")

    # ----- Graph 1: sightings per year -----
    # Count how many rows each year has, in year order
    year_counts = fdf["Year"].value_counts().sort_index().reset_index()
    year_counts.columns = ["Year", "Sightings"]

    fig_year = px.line(year_counts, x="Year", y="Sightings", markers=True,
                       title="Sightings per year", template=THEME, color_discrete_sequence=[GREEN])
    st.plotly_chart(fig_year)

    # Find the row with the most sightings, then read its year and count
    best_row = year_counts.loc[year_counts["Sightings"].idxmax()]
    peak_year = int(best_row["Year"])
    peak_count = int(best_row["Sightings"])
    st.write(f"Observation: {peak_year} had the most sightings ({peak_count:,}).")

    # ----- Graph 2: top 10 shapes -----
    # Count rows per shape and keep the 10 biggest
    shape_counts = fdf["Shape"].value_counts().head(10).reset_index()
    shape_counts.columns = ["Shape", "Sightings"]
    shape_counts = shape_counts.sort_values("Sightings")   # so the biggest bar is on top

    fig_shape = px.bar(shape_counts, x="Sightings", y="Shape", orientation="h",
                       title="Top 10 UFO shapes", template=THEME, color_discrete_sequence=[GREEN])
    st.plotly_chart(fig_shape)

    # What percent of all sightings is the top shape?
    top_share = fdf["Shape"].value_counts(normalize=True).iloc[0] * 100
    st.write(f"Observation: {top_shape} is the most reported shape, making up {top_share:.1f}% of sightings.")

    # ----- Graph 3: sightings by hour of the day -----
    hour_counts = fdf["Hour"].value_counts().sort_index().reset_index()
    hour_counts.columns = ["Hour", "Sightings"]

    fig_hour = px.bar(hour_counts, x="Hour", y="Sightings",
                      title="Sightings by hour of the day", template=THEME, color_discrete_sequence=[GREEN])
    st.plotly_chart(fig_hour)

    busy_row = hour_counts.loc[hour_counts["Sightings"].idxmax()]
    busy_hour = int(busy_row["Hour"])
    # between(18, 23) is True for sightings from 6 PM to 11 PM; the mean of True/False is the share
    night_share = fdf["Hour"].between(18, 23).mean() * 100
    st.write(f"Observation: The busiest hour is {busy_hour}:00, and {night_share:.1f}% of sightings happen between 6 PM and midnight.")

    # ----- Graph 4: sightings by month -----
    # reindex(months) puts the months in calendar order; dropna removes months with no data
    month_series = fdf["Month"].value_counts().reindex(months).dropna().astype(int)
    month_counts = month_series.reset_index()
    month_counts.columns = ["Month", "Sightings"]

    fig_month = px.bar(month_counts, x="Month", y="Sightings",
                       title="Sightings by month", template=THEME, color_discrete_sequence=[GREEN])
    st.plotly_chart(fig_month)

    best_month = month_series.idxmax()    # name of the month with the most sightings
    best_month_count = month_series.max()
    worst_month = month_series.idxmin()   # name of the month with the fewest sightings
    worst_month_count = month_series.min()
    st.write(f"Observation: {best_month} has the most sightings ({best_month_count:,}), and {worst_month} has the fewest ({worst_month_count:,}).")

# =====================================================
# TAB 2: RELATIONSHIPS (two columns together, and group comparison)
# =====================================================
with tab2:
    st.subheader("How are the columns related?")

    # ----- Graph 5: scatter plot (two numeric columns) -----
    fig_scatter = px.scatter(fdf, x="Year", y="Summary_Length", color="Media", opacity=0.6,
                             title="Year vs length of the description", template=THEME,
                             color_discrete_map={"Y": GREEN, "N": "#8899aa"})
    st.plotly_chart(fig_scatter)

    # Correlation: a number from -1 to 1. Near 0 means no relationship.
    corr_ys = fdf["Year"].corr(fdf["Summary_Length"])
    if pd.isna(corr_ys):
        st.write("Observation: Not enough different values to calculate a correlation.")
    elif abs(corr_ys) < 0.3:
        st.write(f"Observation: The correlation is {corr_ys:.2f}, so year and description length have only a weak relationship.")
    else:
        st.write(f"Observation: The correlation is {corr_ys:.2f}, so year and description length are noticeably related.")

    # ----- Graph 6: correlation heatmap -----
    # corr() compares every pair of numeric columns
    corr = fdf[["Year", "Hour", "Summary_Length"]].corr().round(2)

    fig_heat = px.imshow(corr, text_auto=True, zmin=-1, zmax=1, color_continuous_scale="Viridis",
                         title="Correlation heatmap", template=THEME)
    st.plotly_chart(fig_heat)

    # Put the three different pairs in one list and find the strongest one
    pairs = pd.Series({
        "Year & Hour": corr.loc["Year", "Hour"],
        "Year & Summary_Length": corr.loc["Year", "Summary_Length"],
        "Hour & Summary_Length": corr.loc["Hour", "Summary_Length"],
    }).dropna()   # dropna removes pairs that could not be calculated

    if len(pairs) == 0:
        strongest_pair_text = "not available for this selection"
    else:
        strongest_name = pairs.abs().idxmax()           # name of the pair with the biggest number
        strongest_value = pairs[strongest_name]
        if abs(strongest_value) < 0.3:
            strength = "very weak"
        else:
            strength = "noticeable"
        strongest_pair_text = f"{strongest_name} ({strongest_value:.2f}), which is {strength}"
    st.write(f"Observation: The strongest relationship is {strongest_pair_text}.")

    # ----- Graph 7: compare hours across shapes (numeric vs category) -----
    # Keep only the 6 most common shapes so the chart stays readable
    top_shapes = fdf["Shape"].value_counts().head(6).index
    box_df = fdf[fdf["Shape"].isin(top_shapes)]

    fig_box = px.box(box_df, x="Shape", y="Hour", color="Shape",
                     title="Hour of sighting for the 6 most common shapes", template=THEME)
    st.plotly_chart(fig_box)

    # Middle (median) hour for each shape, sorted from earliest to latest
    medians = box_df.groupby("Shape")["Hour"].median().sort_values()
    earliest_shape = medians.index[0]
    earliest_hour = medians.iloc[0]
    latest_shape = medians.index[-1]
    latest_hour = medians.iloc[-1]
    st.write(f"Observation: The median sighting hour is earliest for {earliest_shape} ({earliest_hour:.0f}:00) and latest for {latest_shape} ({latest_hour:.0f}:00).")

# =====================================================
# TAB 3: FINDINGS AND RAW DATA
# =====================================================
with tab3:
    st.subheader("Key findings")
    st.write(f"1. **Shape:** {top_shape} is the most reported shape ({top_share:.1f}% of sightings).")
    st.write(f"2. **Year:** {peak_year} had the most sightings.")
    st.write(f"3. **Time of day:** the busiest hour is {busy_hour}:00, and {night_share:.1f}% of sightings happen in the evening (6 PM to midnight).")
    st.write(f"4. **Season:** {best_month} is the busiest month.")
    st.write(f"5. **Relationships:** the strongest correlation is {strongest_pair_text}.")

    # Collapsible box showing how many rows each cleaning step removed
    with st.expander("Data cleaning log"):
        st.dataframe(cleaning_log)

    st.subheader("Raw data")
    if st.checkbox("Show raw data"):
        st.dataframe(fdf)
    