from dataclasses import dataclass
from bakery import assert_equal
from drafter import *
import random

hide_debug_information()
set_website_title("WeatherWear")
set_website_framed(False)
set_site_information(
    author="Lauren Hart",
    description="Get personalized outfit recommendations based on your local weather",
    sources=[
        "https://drafter-edu.github.io/drafter/"
    ],
    planning=["https://github.com/lhart-08/WeatherWear-site/blob/main/Copy%20of%20CS1%20Final%20Project%200_%20Pick%20a%20Problem.pdf",
              "https://github.com/lhart-08/WeatherWear-site/blob/main/Copy%20of%20CS1%20Final%20Project%201_%20Design.pdf",
              "https://github.com/lhart-08/WeatherWear-site/blob/main/LLM%20Develop%20and%20Deploy%20Convo.pdf"],
    links=["https://drive.google.com/file/d/1Ia3ZvZ52bmwiMFTzgy1sxj2mXhtJ4T5J/view?usp=sharing"]
)

@dataclass
class Outfit:
    top: str
    bottom: str
    accessories: list[str]
    style: str

"""Outfit stores the individual clothing recommendations"""

@dataclass
class State:
    location: str
    temperature: float
    weather_condition: str
    preferred_style: str
    include_accessories: bool
    outfit_history: list[Outfit]

"""outfit_history stores multiple Outfit instances, include_accessories stores whether the user wants additional accessories, State stores the information that needs to be carried between routes"""

# HOME PAGE
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("Welcome to WeatherWear!"),
        Text("Get personalized outfit recommendations based on your local weather."),
        Button("Plan My Outfit", location_page)])

# LOCATION PAGE
@route
def location_page(state: State) -> Page:
    return Page(state, [
        Header("Where are you located?"),
        Text("Enter your city below."),
        TextBox("new_location", state.location),
        Button("Continue", save_location),
        Button("Home", index)])


# SAVE LOCATION
@route
def save_location(state: State, new_location: str) -> Page:
    state.location = new_location
    return preferences_page(state)


# PREFERENCES PAGE
@route
def preferences_page(state: State) -> Page:
    return Page(state, [
        Header("Choose Your Style"),
        Text("What type of clothing do you prefer?"),
        SelectBox("new_style",
                  ["Casual", "Sporty", "Formal"],
                  state.preferred_style),
        Text("Would you like additional accessories?"),
        CheckBox("new_accessories", state.include_accessories),
        Button("Continue", save_preferences),
        Button("Back", location_page)])


# SAVE PREFERENCES
@route
def save_preferences(state: State, new_style: str,
                     new_accessories: bool) -> Page:
    state.preferred_style = new_style
    state.include_accessories = new_accessories
    return weather_page(state)


# WEATHER PAGE
@route
def weather_page(state: State) -> Page:
    return Page(state, [
        Header("Today's Weather"),
        Text("Enter the current temperature in Fahrenheit."),
        TextBox("new_temperature", state.temperature, "number"),
        Text("Select the current weather condition."),
        SelectBox("new_weather",
                  ["Sunny", "Cloudy", "Rainy", "Snowy", "Windy"],
                  state.weather_condition),
        Button("Save Weather", save_weather),
        Button("Back", preferences_page)])


# SAVE WEATHER
@route
def save_weather(state: State, new_temperature: float,
                 new_weather: str) -> Page:
    state.temperature = new_temperature
    state.weather_condition = new_weather
    return generate_outfit(state)


# GENERATE OUTFIT
@route
def generate_outfit(state: State) -> Page:

    # Determine clothing based on temperature
    if state.temperature < 50:
        tops = ["Sweater", "Hoodie", "Long sleeve shirt",
                "Jacket"]
        bottoms = ["Jeans", "Leggings", "Long pants"]

    elif state.temperature <= 75:
        tops = ["Long sleeve shirt", "T-shirt",
                "Cardigan", "Blouse"]
        bottoms = ["Jeans", "Cargo pants",
                   "Leggings", "Casual trousers"]

    else:
        tops = ["Tank top", "T-shirt", "Short sleeve blouse",
                "Sleeveless top"]
        bottoms = ["Shorts", "Skirt", "Linen pants",
                   "Lightweight trousers"]

    # Adjust clothing based on preferred style
    if state.preferred_style == "Sporty":
        tops = ["Athletic sweatshirt", "Sports T-shirt",
                "Athletic tank top", "Zip-up jacket"]
        bottoms = ["Leggings", "Athletic shorts",
                   "Joggers", "Track pants"]

    elif state.preferred_style == "Formal":
        tops = ["Blouse", "Button-up shirt",
                "Dress shirt", "Formal sweater"]
        bottoms = ["Dress pants", "Tailored trousers",
                   "Formal skirt"]

    # Randomly select clothing
    top = random.choice(tops)
    bottom = random.choice(bottoms)

    # Determine accessories based on weather
    accessories = []

    if state.weather_condition == "Rainy":
        accessories = ["Umbrella", "Rain boots"]

    elif state.weather_condition == "Snowy":
        accessories = ["Scarf", "Gloves"]

    elif state.weather_condition == "Sunny":
        accessories = ["Sunglasses", "Hat"]

    elif state.weather_condition == "Windy":
        accessories = ["Windbreaker", "Scarf"]

    elif state.weather_condition == "Cloudy":
        accessories = ["Light jacket", "Watch"]

    # Check whether the user wants accessories
    if not state.include_accessories:
        accessories = []

    # Create a new Outfit instance
    new_outfit = Outfit(
        top,
        bottom,
        accessories,
        state.preferred_style)

    # Add the outfit to the user's history
    state.outfit_history.append(new_outfit)

    return Page(state, [
        Header("Your Outfit Recommendation!"),
        Text("Location: " + state.location),
        Text("Top: " + top),
        Text("Bottom: " + bottom),
        Text("Accessories: " + str(accessories)),
        Text("Style: " + state.preferred_style),
        Button("Generate Another Outfit", generate_outfit),
        Button("View Outfit History", outfit_history),
        Button("Home", index)])


# OUTFIT HISTORY PAGE
@route
def outfit_history(state: State) -> Page:
    content = [
        Header("Your Outfit History!"),
        Text("Here are your previously generated outfits:")]

    # Display each saved outfit
    for outfit in state.outfit_history:
        content.append(Header(outfit.style + " Outfit"))
        content.append(Text("Top: " + outfit.top))
        content.append(Text("Bottom: " + outfit.bottom))
        content.append(Text("Accessories: " + str(outfit.accessories)))

    content.append(Button("Generate Another Outfit", generate_outfit))
    content.append(Button("Clear History", clear_history))
    content.append(Button("Home", index))

    return Page(state, content)


# CLEAR OUTFIT HISTORY
@route
def clear_history(state: State) -> Page:
    state.outfit_history = []

    return Page(state, [
        Header("Outfit History Cleared!"),
        Text("Your saved outfits have been removed."),
        Button("Generate an Outfit", generate_outfit),
        Button("Home", index)])


start_server(State(
    location="",
    temperature=70.0,
    weather_condition="Sunny",
    preferred_style="Casual",
    include_accessories=True,
    outfit_history=[]))
