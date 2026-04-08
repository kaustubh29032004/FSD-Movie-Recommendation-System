import streamlit as st
from utils.auth import Auth
from utils.database import Database
from utils.helpers import load_css

st.set_page_config(page_title="Home", page_icon="🏠", layout="wide")
load_css()

auth = Auth()
user = auth.require_auth()

# Redirect to main app
st.switch_page("Movie_Recommendation_System.py")