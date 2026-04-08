import streamlit as st
import pandas as pd
from utils.database import Database
from utils.auth import Auth
from utils.helpers import load_css, show_success_message, show_error_message, display_poster_with_fallback
from utils.recommendations import HybridRecommender

# Page configuration
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state with persistence
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'user_id' not in st.session_state:
    st.session_state.user_id = None



# Load custom CSS
load_css()

# Initialize components
auth = Auth()
db = Database()

def show_login_page():
    """Display login/register page"""
    st.title("🎬 Movie Recommendation System")
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login to Your Account")
        with st.form("login_form"):
            username_or_email = st.text_input("Username or Email")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login")
            
            if login_button:
                if username_or_email and password:
                    success, user, message = auth.login_user(username_or_email, password)
                    if success:
                        show_success_message(message)
                        st.rerun()
                    else:
                        show_error_message(message)
                else:
                    show_error_message("Please fill in all fields")
    
    with tab2:
        st.subheader("Create New Account")
        with st.form("register_form"):
            new_username = st.text_input("Choose Username")
            new_email = st.text_input("Email Address")
            new_password = st.text_input("Choose Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            register_button = st.form_submit_button("Register")
            
            if register_button:
                if new_username and new_email and new_password and confirm_password:
                    if new_password != confirm_password:
                        show_error_message("Passwords do not match")
                    else:
                        success, message = auth.register_user(new_username, new_email, new_password)
                        if success:
                            show_success_message(message + " Please login with your credentials.")
                        else:
                            show_error_message(message)
                else:
                    show_error_message("Please fill in all fields")

def show_sidebar():
    """Display sidebar navigation"""
    with st.sidebar:
        st.title("🎬 Movie Recommendation System")
        
        if auth.is_authenticated():
            user = auth.get_current_user()
            st.write(f"Welcome, **{user['username']}**!")
            
            # User stats
            stats = db.get_user_stats(user['id'])
            st.metric("Movies Rated", stats['total_ratings'])
            st.metric("Watchlist", stats['watchlist_count'])
            st.metric("Avg Rating", f"{stats['avg_rating']:.1f}⭐")
            
            st.markdown("---")
            
            # Navigation
            st.subheader("Navigation")
            
            # Logout button
            if st.button("🚪 Logout", use_container_width=True):
                auth.logout_user()
                st.rerun()
        else:
            st.write("Please log in to access all features")

def main():
    """Main application logic"""
    show_sidebar()
    
    if not auth.is_authenticated():
        show_login_page()
    else:
        # Main dashboard
        user = auth.get_current_user()
        st.title(f"🏠 Welcome back, {user['username']}!")
        
        # Get user stats
        stats = db.get_user_stats(user['id'])
        
        # Display stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Movies Rated", stats['total_ratings'])
        with col2:
            st.metric("Watchlist Items", stats['watchlist_count'])
        with col3:
            st.metric("Average Rating", f"{stats['avg_rating']:.1f}⭐")
        with col4:
            st.metric("Member Since", "2026")
        
        st.markdown("---")
        
        # Recommendations section
        st.subheader("🎯 Recommended For You")
        
        try:
            # Get movies and ratings data
            movies_df = db.get_all_movies()
            ratings_df = db.get_all_ratings()
            
            if len(movies_df) > 0:
                # Initialize recommender
                recommender = HybridRecommender()
                recommender.fit(movies_df, ratings_df)
                
                # Get recommendations (exclude watched movies)
                watched_movies = db.get_movies_by_watch_status(user['id'], 'watched')
                watched_ids = watched_movies['id'].tolist() if len(watched_movies) > 0 else []
                
                if stats['total_ratings'] > 0:
                    recommendations = recommender.recommend(user['id'], movies_df, n=12, exclude_ids=watched_ids)
                    # If not enough recommendations, supplement with top-rated content
                    if len(recommendations) < 12:
                        additional = recommender.handle_cold_start(movies_df, n=12-len(recommendations), exclude_ids=watched_ids + [r['id'] for r in recommendations])
                        recommendations.extend(additional)
                else:
                    recommendations = recommender.handle_cold_start(movies_df, n=12, exclude_ids=watched_ids)
                
                if recommendations:
                    # Display recommendations in 4x3 grid
                    for row_start in range(0, len(recommendations), 4):
                        cols = st.columns(4)
                        row_movies = recommendations[row_start:row_start + 4]
                        
                        for col_idx, movie in enumerate(row_movies):
                            with cols[col_idx]:
                                display_poster_with_fallback(
                                    movie.get('poster_url', ''), 
                                    movie.get('title', 'Unknown Title'), 
                                    180
                                )
                                
                                st.write(f"**{movie['title']}**")
                                if movie.get('rating', 0) > 0:
                                    st.write(f"⭐ {movie['rating']:.1f}")
                                st.caption(f"{movie.get('release_year', 'N/A')}")
                                
                                if st.button(f"View", key=f"rec_{movie['id']}", use_container_width=True):
                                    st.session_state.selected_movie = movie['id']
                                    st.switch_page("pages/2_🎬_Browse.py")
                else:
                    st.info("No recommendations available yet. Rate some movies to get personalized suggestions!")
            else:
                st.info("No movies in database. Please run setup.py to populate with sample data.")
        
        except Exception as e:
            st.error(f"Error loading recommendations: {str(e)}")
        
        st.markdown("---")
        
        # Top rated content sections
        col_movies, col_series = st.columns(2)
        
        with col_movies:
            st.subheader("🏆 Top Rated Movies")
            try:
                top_movies = db.get_top_rated_movies(3, "movie")
                if len(top_movies) > 0:
                    for _, movie in top_movies.iterrows():
                        with st.container():
                            display_poster_with_fallback(
                                movie.get('poster_url', ''), 
                                movie.get('title', 'Unknown Title'), 
                                150
                            )
                            
                            st.write(f"**{movie['title']}**")
                            st.write(f"⭐ {movie['rating']:.1f}")
                            
                            if st.button(f"View Details", key=f"top_movie_{movie['id']}"):
                                st.session_state.selected_movie = movie['id']
                                st.switch_page("pages/2_🎬_Browse.py")
                else:
                    st.info("No top rated movies available.")
            except Exception as e:
                st.error(f"Error loading top movies: {str(e)}")
        
        with col_series:
            st.subheader("📺 Top Rated TV Series")
            try:
                top_series = db.get_top_rated_movies(3, "series")
                if len(top_series) > 0:
                    for _, series in top_series.iterrows():
                        with st.container():
                            display_poster_with_fallback(
                                series.get('poster_url', ''), 
                                series.get('title', 'Unknown Title'), 
                                150
                            )
                            
                            st.write(f"**{series['title']}**")
                            st.write(f"⭐ {series['rating']:.1f}")
                            
                            if st.button(f"View Details", key=f"top_series_{series['id']}"):
                                st.session_state.selected_movie = series['id']
                                st.switch_page("pages/2_🎬_Browse.py")
                else:
                    st.info("No top rated TV series available.")
            except Exception as e:
                st.error(f"Error loading top series: {str(e)}")
        
        # Quick actions
        st.markdown("---")
        st.subheader("🚀 Quick Actions")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            if st.button("🎬 Browse All", use_container_width=True):
                st.switch_page("pages/2_🎬_Browse.py")
        with col2:
            if st.button("📋 My Watchlist", use_container_width=True):
                st.switch_page("pages/3_📋_Watchlist.py")
        with col3:
            if st.button("⭐ My Ratings", use_container_width=True):
                st.switch_page("pages/4_⭐_My_Ratings.py")
        with col4:
            if st.button("🔍 Search Movies", use_container_width=True):
                st.switch_page("pages/5_🔍_Search.py")
        with col5:
            if st.button("🏆 Top Recommenders", use_container_width=True):
                st.switch_page("pages/7_🏆_Top_Recommenders.py")

if __name__ == "__main__":
    main()