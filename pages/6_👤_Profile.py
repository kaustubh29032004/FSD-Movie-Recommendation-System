import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.auth import Auth
from utils.database import Database
from utils.helpers import load_css, display_poster_with_fallback
from collections import Counter

st.set_page_config(page_title="User Profile", page_icon="👤", layout="wide")
load_css()

auth = Auth()
user = auth.require_auth()
db = Database()

st.title("👤 User Profile")

# User basic info
st.subheader("📋 Account Information")
col1, col2 = st.columns(2)

with col1:
    st.write(f"**Username:** {user['username']}")
    st.write(f"**Email:** {user['email']}")

with col2:
    st.write(f"**Member Since:** 2024")
    st.write(f"**User ID:** {user['id']}")

st.markdown("---")

# User statistics
st.subheader("📊 Your Statistics")

stats = db.get_user_stats(user['id'])
ratings_df = db.get_user_ratings(user['id'])

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Movies Rated", stats['total_ratings'])

with col2:
    st.metric("Watchlist Items", stats['watchlist_count'])

with col3:
    st.metric("Average Rating", f"{stats['avg_rating']:.1f}⭐")

with col4:
    if len(ratings_df) > 0:
        highest_rating = ratings_df['rating'].max()
        st.metric("Highest Rating Given", f"{highest_rating}⭐")
    else:
        st.metric("Highest Rating Given", "N/A")

if len(ratings_df) > 0:
    st.markdown("---")
    

    
    # Favorite genres analysis
    st.subheader("🎭 Favorite Genres")
    
    # Get all movies user has rated
    all_movies = db.get_all_movies()
    user_rated_movies = ratings_df.merge(all_movies, left_on='movie_id', right_on='id', how='left')
    
    # Extract genres from rated movies
    genre_ratings = []
    for _, movie in user_rated_movies.iterrows():
        if pd.notna(movie['genres']):
            genres = [g.strip() for g in movie['genres'].split(',')]
            for genre in genres:
                genre_ratings.append({'genre': genre, 'rating': movie['rating_x']})
    
    if genre_ratings:
        genre_df = pd.DataFrame(genre_ratings)
        genre_stats = genre_df.groupby('genre').agg({
            'rating': ['mean', 'count']
        }).round(2)
        
        genre_stats.columns = ['avg_rating', 'count']
        genre_stats = genre_stats.reset_index()
        genre_stats = genre_stats[genre_stats['count'] >= 2]  # Only genres with 2+ ratings
        genre_stats = genre_stats.sort_values('avg_rating', ascending=False)
        
        if len(genre_stats) > 0:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Top Rated Genres:**")
                for _, genre in genre_stats.head(5).iterrows():
                    st.write(f"• {genre['genre']}: {genre['avg_rating']:.1f}⭐ ({int(genre['count'])} movies)")
            
            with col2:
                pass
    
    # Recent activity
    st.subheader("🕒 Recent Activity")
    recent_ratings = ratings_df.head(5)
    
    for _, rating in recent_ratings.iterrows():
        col1, col2 = st.columns([1, 4])
        
        with col1:
            display_poster_with_fallback(rating.get('poster_url', ''), rating.get('title', ''), width=80, imdb_id=rating.get('imdb_id', ''))
        
        with col2:
            st.write(f"**{rating['title']}** ({rating['release_year']})")
            st.write(f"Rated: {'⭐' * int(rating['rating'])} ({rating['rating']}/5)")
            st.write(f"Date: {rating['timestamp'][:10]}")
        
        st.markdown("---")

else:
    st.info("Start rating movies to see detailed statistics and preferences!")

# Account actions
st.subheader("⚙️ Account Actions")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🎬 Browse Movies", use_container_width=True):
        st.switch_page("pages/2_🎬_Browse.py")

with col2:
    if st.button("📋 View Watchlist", use_container_width=True):
        st.switch_page("pages/3_📋_Watchlist.py")

with col3:
    if st.button("⭐ View Ratings", use_container_width=True):
        st.switch_page("pages/4_⭐_My_Ratings.py")