#importing packages
import streamlit as st
import pandas as pd

#Make widescreen
st.set_page_config(layout="wide")


#Title of App
st.title("Winter Olympics Data Exploration Tool")

#Quick Description of Dataset
st.write("With the 2026 Winter Olympics kicking off this week, I am creating this app to help with the fans researching the history of the Winer Games.  The dataset analyzes 120 years of Olympic Game history from 1924-2014.  The data columns include: Year, City, Sport, Country, Gender, Event, and Medal.  This app will allows fans of the Winter Olympic games to easily filter the data which can be exported, as well as show bar charts of how each country has performed throughout various time periods and evenets.")


#Load Dataset Function
@st.cache_data
def load_data():
    data = pd.read_csv("WinterSD.csv")
    df_clean = data.drop_duplicates()
    return df_clean

#Call load data and save to variable
df = load_data()

st.title("Interactive Filters")

#Dropdown Menu Filter
sport_select = st.selectbox("Select a sport: ", ["All"] + sorted(df["Sport"].unique()))

#Filter Dataset by year and sport
if sport_select != "All":
    filtered_df = df[
    (df["Sport"]==sport_select)]
else:
    filtered_df = df.copy()

#Slider Filter
year_range = st.slider("Select year range:", int(df["Year"].min()),int(df["Year"].max()),(int(df["Year"].min()),int(df["Year"].max())))

#Filter 
filtered_df = filtered_df[(filtered_df["Year"]>=year_range[0])&
(filtered_df["Year"]<=year_range[1])]

#Select Filter for Events in said sport
event_select = st.selectbox("Select an event: ", ["All"]+sorted(filtered_df["Event"].unique()))

#filter by event if not "all"
if event_select != "All":
    filtered_df = filtered_df[filtered_df["Event"] == event_select]

#Checkbox
gold_only = st.checkbox("Show gold medals only")

#filter dataframe to only include gold medals if condition is met
if gold_only == True:
    filtered_df = filtered_df[filtered_df["Medal"]=="Gold"]

#Display Filtered Dataframe
st.header("Winter Olympics Medal Dataset")
st.dataframe(filtered_df)


#Analytics
st.header("Insights & Analytics")

#medals by country
year_info = f"{year_range[0]} to {year_range[1]}"
sport_info = sport_select if sport_select != "All" else "All Sports"
event_info = event_select if event_select != "All" else "All Events"
gold_info = "Gold Medals" if gold_only else "Total Medals"


#Create a bar chart that gives medal counts by country based on the filters above
medals_by_country = filtered_df["Country"].value_counts()
st.write(f"### {gold_info} by Country ({year_info}), {sport_info}: {event_info})")
st.bar_chart(medals_by_country)


# Select countries for time series analysis
country_options = sorted(filtered_df["Country"].unique())
selected_countries = st.multiselect(
    "Select countries to include in time series:", 
    options=country_options,
    default= country_options[:1] 
)

#If there are countries selected, filter dataframe, if not the show all
if selected_countries:
    filtered_country_df = filtered_df[filtered_df["Country"].isin(selected_countries)]
else:
    filtered_country_df = filtered_df.copy()  # If nothing selected, show all


#if statement to check if dataframe is empty first
if not filtered_country_df.empty:
    # Group by Year and Country
    medals_by_year_country = (
        filtered_country_df.groupby(["Year", "Country"])["Medal"]
        .count()
        .unstack(fill_value=0)  # Each country becomes a column
    )

    #display line graph
    st.write(f"### {gold_info} Over Time by Country ({sport_info}: {event_info})")
    st.line_chart(medals_by_year_country)
else:
    #write that there is no data based on filters to ensure no error is there
    st.write("No medals available for selected fields")