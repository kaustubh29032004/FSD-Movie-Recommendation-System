import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.auth import Auth
from utils.database import Database
from utils.helpers import load_css, show_success_message, show_error_message, display_star_rating, create_star_rating_input, display_poster_with_fallback

st.set_page_config(page_title="My Ratings", page_icon="⭐", layout="wide")
load_css()

auth = Auth()
user = auth.require_auth()
db = Database()

st.title("⭐ My Ratings")

# Get user's ratings
ratings_df = db.get_user_ratings(user['id'])

if len(ratings_df) == 0:
    st.info("You haven't rated any movies yet! Browse movies and start rating them.")
    if st.button("🎬 Browse Movies"):
        st.switch_page("pages/2_🎬_Browse.py")
else:
    # Display statistics
    avg_rating = ratings_df['rating'].mean()
    total_ratings = len(ratings_df)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Ratings", total_ratings)
    with col2:
        st.metric("Average Rating", f"{avg_rating:.1f}⭐")
    with col3:
        most_common_rating = ratings_df['rating'].mode().iloc[0]
        st.metric("Most Common Rating", f"{most_common_rating}⭐")
    

    
    st.markdown("---")
    st.subheader("🎬 Your Rated Movies")
    
    # Sort options
    sort_options = {
        "Most Recent": ("timestamp", False),
        "Oldest First": ("timestamp", True),
        "Highest Rated": ("rating", False),
        "Lowest Rated": ("rating", True),
        "Title A-Z": ("title", True)
    }
    
    sort_choice = st.selectbox("Sort by", list(sort_options.keys()))
    sort_column, ascending = sort_options[sort_choice]
    
    sorted_ratings = ratings_df.sort_values(sort_column, ascending=ascending)
    
    # Display rated movies
    for _, rating in sorted_ratings.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                display_poster_with_fallback(rating.get('poster_url', ''), rating.get('title', ''), width=120, imdb_id=rating.get('imdb_id', ''))
            
            with col2:
                st.subheader(rating['title'])
                st.write(f"📅 {rating['release_year']}")
                st.write(f"Your Rating: {display_star_rating(rating['rating'])}")
                st.write(f"Rated on: {rating['timestamp'][:10]}")
                
                # Update rating
                new_rating = create_star_rating_input(rating['rating'], f"update_rating_{rating['movie_id']}")
                
                col_update, col_remove, col_view = st.columns(3)
                
                with col_update:
                    if st.button("Update Rating", key=f"update_{rating['movie_id']}"):
                        if new_rating != rating['rating']:
                            if db.add_rating(user['id'], rating['movie_id'], new_rating):
                                show_success_message(f"Updated rating for '{rating['title']}'!")
                                st.rerun()
                            else:
                                show_error_message("Failed to update rating")
                
                with col_view:
                    if st.button("View Movie", key=f"view_{rating['movie_id']}"):
                        st.session_state.selected_movie = rating['movie_id']
                        st.switch_page("pages/2_🎬_Browse.py")
            
            st.markdown("---")

# Quick actions
st.subheader("Quick Actions")
col1, col2 = st.columns(2)

with col1:
    if st.button("🎬 Rate More Movies", use_container_width=True):
        st.switch_page("pages/2_🎬_Browse.py")

with col2:
    if st.button("📋 View Watchlist", use_container_width=True):
        st.switch_page("pages/3_📋_Watchlist.py")