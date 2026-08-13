import streamlit as st
import pandas as pd
import streamlit_extras
from typing import List
from streamlit_searchbox import st_searchbox
from millify import millify
import wikipedia
import os
from streamlit_card import card
from streamlit_extras.colored_header import colored_header
import pixabay
import plotly.express as px
import matplotlib.pyplot as plt
from requests.exceptions import RequestException


st.set_page_config(
    page_title=("GeoPolitical Data Science App"),
    page_icon=(":tada:"),
    layout=("wide")
)

pd.options.plotting.backend = "matplotlib"

# Read the Geodataset using the pandas read_csv function and store it in the 'geoData' variable
@st.cache
def read_geodata():
    df = pd.read_csv(r"./dataset/geodata.csv")
    return df

geoData = read_geodata()

# Read the GDPdataset using the pandas read_csv function and store it in the 'geoData' variable
@st.cache
def read_gdpdata():
    gdpDF = pd.read_csv(r"./dataset/gdp_dataset.csv")
    return gdpDF

gdpData = read_gdpdata()

# Extract the 'Country Name' column from the dataset and convert it to a list of strings
countryList = geoData["Country Name"].tolist()

# Define the search function to return suggestions based on the input search term
def search_function(search_term: str) -> List[str]:
    suggestions = []
    # Loop through the list of countries
    for country in countryList:
        # Check if the search term appears in the country name (case-insensitive)
        if search_term.lower() in country.lower():
            suggestions.append(country)
    return suggestions

# Sidebar Code

with st.sidebar:
    st.image(
        r"./media/logo.png"
    )
    
    st.header(
        " **Global Analysis App :tada:**"
        )

    with st.expander("Datasets & Last Updated :"):
        st.write("""
                *   Population Analysis : 2022
                *   Religion Analysis   : 2022
                *   National Leader     : 2018
                *   Happiness Rank      : 2020
                *   Freedom Rank        : 2022
                *   Press Freedom Index : 2018               
                *   Democracy Ratings   : 2022
                *   COVID-19 Data       : 2022
                *   GDP Stats           : 2021            
                *   Economy Analysis    : 2022
                *   Development Analysis: 2022
                *   Energy Production   : 2019            
                """)

    with st.expander("Omitted Countries :"):
        st.write("""
                 #### Due to unserialized/unreliable data, 33 Countries Below are ommitted
                *   Andorra
                *   Anguilla
                *   Bonaire
                *   British Virgin Islands
                *   Cayman Islands
                *   Dominica
                *   Falkland Islands (Malvinas)
                *   Gibraltar
                *   Holy See
                *   Isle of Man
                *   Liechtenstein                
                *   Monaco
                *   Montserrat
                *   Saint Helena
                *   Saint Kitts and Nevis
                *   Saint Pierre and Miquelon
                *   Tokelau
                *   Tuvalu
                *   American Samoa
                *   Channel Islands
                *   Faroe Islands
                *   French Guiana
                *   Guadeloupe
                *   Guam
                *   Martinique
                *   Mayotte
                *   Niue
                *   Northern Mariana Islands
                *   United States Virgin Islands
                *   Wallis and Futuna Islands
                *   Western Sahara
                *   San Marino
                *   Sint Maarten (Dutch part)
                """)

### Begin Main Body :
        
# Use the st_searchbox function to create a search box
country_name = st_searchbox(
    search_function,
    key="searchbox_1"
)

if not country_name:
  st.warning('Please select a country.')
  st.stop()
  
# Use the country name selected by the user to create the final message
st.success("Currently analyzing country: %s" % country_name)

# Generate a query to create a df as per our search input. The display name is
# only used to find the geographic record; datasets are joined by ISO code.
statDf = geoData.query("`Country Name` == @country_name")

if len(statDf.index) != 1:
    st.error(
        f"Country profile data for {country_name} is unavailable or ambiguous. "
        "Please select another country."
    )
    st.stop()

country = statDf.iloc[0]
if pd.isna(country["ISO_Code"]) or not str(country["ISO_Code"]).strip():
    st.error(
        f"Country profile data for {country_name} has no usable ISO identifier. "
        "Please select another country."
    )
    st.stop()

ISO_Code = str(country["ISO_Code"]).strip()
gdpDf = gdpData.query("ISO_Code == @ISO_Code")

# A missing GDP row (or a row without numeric history) must not prevent the
# geographic and demographic portions of the profile from rendering.
if gdpDf.empty:
    gdp_history = pd.Series(dtype="float64")
else:
    gdp_year_columns = [column for column in gdpDf.columns if column.isdigit()]
    gdp_history = pd.to_numeric(
        gdpDf.iloc[0][gdp_year_columns], errors="coerce"
    ).dropna()

#Variable generation

## ## GeoDataset - From the First Dataframe :

totalPop   = int(geoData["Population (2022)"].sum())
totalMass  = int(geoData["Surface area (km2)"].sum())

## GeoDataset - From the Second (Query Based) Dataframe :

CountryCode = str(country["Code"])
Continent = str(country["Continent"])
Region = str(country["Region"])
Language = str(country["Language"])
Population = int(country["Population (2022)"])
landMass = int(country["Surface area (km2)"])
capital = str(country["Capital"])
nationType = str(country["Nation Type"])
UniversalCurrency = str(country["Universal Currency"])
nationGDP = str(country["GDP million US$"])
gdpGrowth = str(country["GDP growth %"])
gdpCapita = str(country["GDP/capita US$"])
tradeBalance = str(country["Trade: Balance (million US$)"])
mainExport = str(country["Country Main Export"])
globalRank = str(country["Rank"])

### Methods and Functions :

REMOTE_IMAGE_FALLBACK = "./media/logo.png"


def country_summary_fallback(country_name: str) -> str:
    return (
        f"A remote summary for {country_name} is currently unavailable. "
        "The country data shown below is still available."
    )

@st.experimental_memo
def imgpath_gen(CountryCode):
    imgpath = ("./media/flags/%s.png" % (CountryCode.lower()))  
    # Check if the flag image exists
    if os.path.exists(imgpath):
        return imgpath
    else:
        return "Flag image not found for the given country code."

@st.experimental_memo
def get_country_page(country_name):
    try:
        return wikipedia.summary(country_name, sentences=4)
    except (
        wikipedia.exceptions.DisambiguationError,
        wikipedia.exceptions.PageError,
        wikipedia.exceptions.HTTPTimeoutError,
        RequestException,
        ConnectionError,
        TimeoutError,
    ):
        return country_summary_fallback(country_name)

@st.experimental_memo
def population_percentage(x: int,y: int) -> str:
    percent = (x/y*100)
    return str(percent)

percentage_func = millify(
    population_percentage(Population,totalPop),
    precision=2,
    drop_nulls=False,
    prefixes=["Home to"]
    ).__add__("% of global Population")

landMassPercent_func = millify(
    population_percentage(landMass, totalMass),
    precision=2,
    drop_nulls=False,
    prefixes=["Contains"],
).__add__("% of World Surface Area")

initial_dir = os.getcwd()

@st.experimental_memo
def imgLoderfunc(country_name: str) -> str:
    try:
        pixabay_key = st.secrets.get("pxkey")
    except Exception:
        # Streamlit can also raise a configuration error when no secrets file exists.
        return REMOTE_IMAGE_FALLBACK

    if not pixabay_key:
        return REMOTE_IMAGE_FALLBACK

    try:
        pixabay_client = pixabay.core(pixabay_key)
        # Use the 'query' method to search for images with the given query
        results = pixabay_client.query(country_name)
        # Check if there are any search results
        # print(results[0].getPageURL())
        if not results:
            return REMOTE_IMAGE_FALLBACK
        # Get the first result from the search
        first_result = results[0].getLargeImageURL()
        # Return the URL of the image
        return first_result or REMOTE_IMAGE_FALLBACK
    except Exception:
        # The dataset-backed page should remain usable if Pixabay is unavailable.
        return REMOTE_IMAGE_FALLBACK

#The Big Map Thing

def get_country_coordinates(ISO_Code):
    lat = country['Latitude']
    lon = country['Longitude']
    return lat, lon

lat, lon = get_country_coordinates(ISO_Code)

country_map = px.scatter_geo(
    geoData,
    locations='ISO_Code',
    #projection='orthographic',
    color='Continent',
    opacity= 0.8,
    hover_name='Country Name',
    hover_data=['Population (2022)','Surface area (km2)'],
    center=dict(lat=lat,lon=lon),
    )
country_map.update_geos(
    visible=False, resolution=50,
    showcountries=True, countrycolor="RebeccaPurple",
    showcoastlines=True, coastlinecolor="RebeccaPurple",
    showland=True, landcolor="LightGreen",
    showocean=True, oceancolor="LightBlue",
    lataxis_showgrid=True, 
    lonaxis_showgrid=True,
     #showlakes=True, lakecolor="Blue",
     #showrivers=True, rivercolor="Blue"
    )
country_map.update_layout(
    height=450,
    geo = dict(
        projection_scale=5, #this is kind of like zoom
        center=dict(lat=lat, lon=lon)),
        #margin={"r":0,"t":0,"l":0,"b":0}
    )

country_globe = px.scatter_geo(
    geoData,
    locations='ISO_Code',
    projection='orthographic',
    color='Continent',
    opacity= 0.8,
    hover_name='Country Name',
    hover_data=['Population (2022)','Surface area (km2)'],
    center=dict(lat=lat,lon=lon),
    )
country_globe.update_geos(
    visible=False, resolution=50,
    showcountries=True, countrycolor="crimson",
    showcoastlines=True, coastlinecolor="RebeccaPurple",
    showland=True, landcolor="Cyan",
    showocean=True, oceancolor="LightBlue",
    lataxis_showgrid=False, 
    lonaxis_showgrid=False,
    showlakes=True, lakecolor="Blue",
    showrivers=True, rivercolor="Blue"
    )
country_globe.update_layout(
    height=450,
    geo = dict(
        projection_scale=2, #this is kind of like zoom
        center=dict(lat=lat, lon=lon)),
    margin={"r":0,"t":0,"l":0,"b":0}
    )

religions = ['Hindus', 'Islam', 'Jews', 'Atheist', 'Other Groups', 'Christians', 'Buddists', 'Pagen Religions']
religion_plot = statDf[religions]
reliplot_transposed = religion_plot.T

barchart = px.bar(
    reliplot_transposed,
    )
barchart.update_layout(
    showlegend=False
)
pichart = px.pie(reliplot_transposed,
                 values=reliplot_transposed.columns[0], 
                 names=reliplot_transposed.index,
                 color_discrete_sequence=px.colors.sequential.RdBu
                 )


#Basic KPI 4 Coloums

gridA1, gridA2, gridA3, gridA4 = st.columns(4)

with gridA1:

    st.metric(
        label="Continent & Region",
        value=Continent,
        delta=Region,
        help=(country_name+" is a Part of "+Continent +" continent. It is located in the "+Region)
    )
        
with gridA2:
    
    st.metric(
        label="Language",
        value=Language,
        help=("In "+country_name+"'s, The Primary language is "+Language +".")        
    )

with gridA3:
    
    st.metric(
        label="Population",
        value=millify(Population, precision=2, drop_nulls=False),
        #delta=(Population/totalPop * 100), this works, removed due to better percent func  
        delta=(percentage_func)
    )

with gridA4:
    
    st.metric(
        label="Land Mass",
        value=millify(landMass, precision=2, drop_nulls=False, prefixes=[" KM2"]),
        delta=(landMassPercent_func)
    )
    
gridB1, gridB2 = st.columns([8, 2])

with gridB1:
    country_summary = get_country_page(country_name)
    if country_summary == country_summary_fallback(country_name):
        st.warning("The Wikipedia summary is unavailable; dataset-backed country details remain available.")
    st.write(country_summary)

with gridB2:
    st.image(imgpath_gen(CountryCode))
    st.write("\n" +country_name+" Global Rank is: "+globalRank)

colored_header(
    label=country_name+ " Nation Key Demographic",
    description=Region + " Region",
    color_name="violet-70",
)

country_image = imgLoderfunc(country_name)
capital_image = imgLoderfunc(capital)
if REMOTE_IMAGE_FALLBACK in (country_image, capital_image):
    st.info("Remote country imagery is unavailable, so a local placeholder is being used.")

gridC1, gridC2, gridC3 = st.columns(3)

with gridC1: 
    acapitalstat = card(
        title=capital,
        text=(country_name+" Capital."),
        image=country_image,
    )

with gridC2:
    acapitalstat = card(
        title=UniversalCurrency,
        text=(country_name+" Currency."),
        image=country_image,
    )
    
with gridC3:
    acapitalstat = card(
        title=nationType,
        text=(country_name+" is a "+nationType+" Nation Type."),
        image=country_image,
    )

colored_header(
    label=country_name+ " Nation Economic Stats",
    description=Region + " Region",
    color_name="orange-70",
)

gridD1, gridD2 = st.columns([1, 4])

# Cleaning the $ Mark :
def cleanNationGDP(nationGDP: str) -> int:
    # Remove the $ symbol and any commas
    cleaned = nationGDP.replace("$", "").replace(",", "")
    # Convert the cleaned string to a float
    gdp = float(cleaned)
    # Round the float to the nearest integer
    gdp_rounded = round(gdp)
    # Convert the rounded float to an integer and return it
    return int(gdp_rounded*1000000)
cleanedgdp = millify(
    cleanNationGDP(nationGDP),
    precision=2,
    drop_nulls=True,
)

with gridD1:
        st.metric(
        label="Gross Domestic Produce",
        value=cleanedgdp,
        delta=(f"{gdpGrowth}% GDP Growth"),
        help=("Nation GDP as of Year: 2022")
    )
        st.metric(
        label="GDP/capita US$",
        value=gdpCapita,
        delta=(tradeBalance+"(Mill $) Trade Bal."),
        help=("International Trade Balance as of Year: 2022")
    )
        st.metric(
        label="Main Export",
        value=mainExport
    )

with gridD2:
        if gdp_history.empty:
            st.info(f"GDP history is not available for {country_name}.")
        else:
            st.area_chart(gdp_history)

colored_header(
    label=country_name+ " Nation Population Stats",
    description=Region + " Region",
    color_name="violet-70",
)

gridE1, gridE2 = st.columns([2, 3])

with gridE1:
    happinesscard = card(
        title=(f"{statDf['Happiness Rank'].values[0]}"),
        text=(f"Is the Happiness Rank of {country_name} with {statDf['Urban population %'].values[0]}% Urban Population"),
        image=capital_image,
    )
    st.subheader(f"{country_name} Details")
    st.write(f" Independence Status: {country['Independent']} || Obtained Freedom in: {str(country['Independence Year'])}")
    st.write(f" It is a {country['Governence']} with {country['Leader']} as last known Leader. It is placed under WHO Region of {country['WHO Regions']}")
       
with gridE2:
    
    tab1, tab2, tab3, tab4 = st.tabs(["Country Location [Map View]", "World Location [Global View]",
                                      "Religion Plotting [Bar Chart]","Religion Plotting [Pi Chart]"])
    
    with tab1:
        st.plotly_chart(
            country_map,
            use_container_width=True,
            sharing="streamlit",
            #theme="streamlit",
            theme=None
        )

    with tab2:
        st.plotly_chart(
            country_globe,
            use_container_width=True,
            sharing="streamlit",
            theme=None,
        )

    with tab3:
        st.plotly_chart(barchart,use_container_width=True,theme=None)    

    with tab4:    
        st.plotly_chart(pichart,use_container_width=True)
