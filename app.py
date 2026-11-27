import streamlit as st
from src.pages.inventory_planning import inventory_planning_page
from src.pages.home import show as home_page
from src.pages.collections import show as collections_page
from src.pages.inventory import show as inventory_page
from src.pages.sales import show as sales_page
from src.pages.upload import show as upload_page
from src.pages.settings import show as settings_page
from src.pages.todays_route import (
    show as todays_route_page,
)
st.set_page_config(
    page_title="Pharma Intelligence",
    page_icon="💊",
    layout="wide"
)

st.sidebar.title("💊 Pharma Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📅 Today's Route",
        "💰 Collections",
        "📦 Inventory",
        "📦 Inventory Planning",
        "📈 Sales",
        "⬆ Upload",
        "⚙ Settings",
    ]
)

if page == "🏠 Dashboard":
    home_page()

elif page == "📅 Today's Route":
    todays_route_page()

elif page == "⬆ Upload Reports":
    upload_page()

elif page == "💰 Collections":
    collections_page()

elif page == "📦 Inventory":
    inventory_page()

elif page == "📦 Inventory Planning":
    inventory_planning_page()

elif page == "📈 Sales":
    sales_page()

else:
    settings_page()