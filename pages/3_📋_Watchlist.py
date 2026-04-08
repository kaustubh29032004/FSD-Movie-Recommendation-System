import streamlit as st
from utils.auth import Auth
from utils.database import Database
from utils.helpers import load_css, show_success_message, show_error_message, display_star_rating, display_poster_with_fallback

st.set_page_config(page_title="My Watchlist", page_icon="📋", layout="wide")
load_css()

auth = Auth()
user = auth.require_auth()
db = Database()

st.title("📋 My Watchlist")

# Get user's watchlist
watchlist_df = db.get_watchlist(user['id'])

if len(watchlist_df) == 0:
    st.info("Your watchlist is empty! Browse movies and add some to your watchlist.")
    if st.button("🎬 Browse Movies"):
        st.switch_page("pages/2_🎬_Browse.py")
else:
    st.write(f"You have **{len(watchlist_df)}** movies in your watchlist")
    st.markdown("---")
    
    # Display watchlist movies in grid
    cols = st.columns(3)
    
    for i, (_, movie) in enumerate(watchlist_df.iterrows()):
        with cols[i % 3]:
            with st.container():
                # Movie poster
                display_poster_with_fallback(movie.get('poster_url', ''), movie.get('title', ''), width=200, imdb_id=movie.get('imdb_id', ''))
                
                # Movie details
                st.write(f"**{movie['title']}**")
                st.write(f"📅 {movie['release_year']}")
                
                if movie['rating'] > 0:
                    st.write(f"⭐ {movie['rating']:.1f}")
                
                if movie.get('genres'):
                    genres_list = movie['genres'].split(',')[:2]
                    genre_text = ', '.join([g.strip() for g in genres_list])
                    st.caption(genre_text)
                
                # Action buttons
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("View Details", key=f"view_{movie['movie_id']}"):
                        st.session_state.selected_movie = movie['movie_id']
                        st.switch_page("pages/2_🎬_Browse.py")
                
                with col2:
                    if st.button("Remove", key=f"remove_{movie['movie_id']}"):
                        if db.remove_from_watchlist(user['id'], movie['movie_id']):
                            show_success_message(f"Removed '{movie['title']}' from watchlist!")
                            st.rerun()
                        else:
                            show_error_message("Failed to remove from watchlist")
                
                st.markdown("---")

# Quick actions
st.subheader("Quick Actions")
col1, col2 = st.columns(2)

with col1:
    if st.button("🎬 Browse More Movies", use_container_width=True):
        st.switch_page("pages/2_🎬_Browse.py")

with col2:
    if st.button("🔍 Search Movies", use_container_width=True):
        st.switch_page("pages/5_🔍_Search.py")