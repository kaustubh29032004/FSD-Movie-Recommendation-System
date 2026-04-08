import streamlit as st
import pandas as pd
from datetime import datetime
from utils.auth import Auth
from utils.database import Database
from utils.helpers import (
    load_css, get_unique_genres, filter_movies_by_genre, 
    filter_movies_by_year, paginate_dataframe, get_total_pages,
    create_pagination_controls, create_star_rating_input,
    show_success_message, show_error_message, display_star_rating,
    display_poster_with_fallback
)
from utils.recommendations import ContentBasedRecommender

st.set_page_config(page_title="Browse Movies & Series", page_icon="🎬", layout="wide")
load_css()

auth = Auth()
user = auth.require_auth()
db = Database()

# Initialize session state for pagination
if 'browse_page_number' not in st.session_state:
    st.session_state.browse_page_number = 1

st.title("🎬 Browse Movies & TV Series")

# Scroll to top if needed
if st.session_state.get('scroll_to_top', False):
    st.session_state.scroll_to_top = False
    st.markdown('<script>window.scrollTo(0, 0);</script>', unsafe_allow_html=True)

# Check if a specific movie is selected for details
if 'selected_movie' in st.session_state and st.session_state.selected_movie:
    # Back button at top left
    if st.button("← Back to Browse", key="back_top"):
        st.session_state.selected_movie = None
        st.rerun()
    
    movie_id = st.session_state.selected_movie
    movie = db.get_movie_by_id(movie_id)
    
    if movie:
        # Movie details page
        col1, col2 = st.columns([1, 2])
        
        with col1:
            display_poster_with_fallback(
                movie.get('poster_url', ''), 
                movie.get('title', 'Unknown Title'), 
                300,
                movie.get('release_year', 0),
                movie.get('imdb_id', '')
            )
        
        with col2:
            st.header(movie['title'])
            st.subheader(f"📅 {movie['release_year']}")
            
            if movie['rating'] > 0:
                st.write(f"**Rating:** {display_star_rating(movie['rating'])}")
            
            if movie.get('genres'):
                st.write(f"**Genres:** {movie['genres']}")
            
            if movie.get('director'):
                st.write(f"**Director:** {movie['director']}")
            
            if movie.get('actors'):
                st.write(f"**Cast:** {movie['actors']}")
            
            # User actions
            st.markdown("---")
            st.subheader("Your Actions")
            
            # Watch Status
            current_status = db.get_watch_status(user['id'], movie_id)
            status_options = ["None", "Will Watch", "Watching", "Watched"]
            status_mapping = {"None": None, "Will Watch": "will_watch", "Watching": "watching", "Watched": "watched"}
            
            current_index = 0
            if current_status:
                for i, (label, value) in enumerate(status_mapping.items()):
                    if value == current_status:
                        current_index = i
                        break
            
            selected_status = st.selectbox("Watch Status", status_options, index=current_index, key=f"status_{movie_id}")
            
            if st.button("Update Status", key=f"update_status_{movie_id}"):
                new_status = status_mapping[selected_status]
                if new_status:
                    if db.set_watch_status(user['id'], movie_id, new_status):
                        show_success_message(f"Status updated to {selected_status}!")
                        st.rerun()
                    else:
                        show_error_message("Failed to update status")
            
            # Rating
            current_rating = db.get_user_rating(user['id'], movie_id) or 0
            new_rating = create_star_rating_input(current_rating, f"rating_{movie_id}")
            
            col_rate, col_watchlist = st.columns(2)
            
            with col_rate:
                if st.button("Submit Rating", key=f"rate_{movie_id}"):
                    if db.add_rating(user['id'], movie_id, new_rating):
                        show_success_message(f"Rated {movie['title']} with {new_rating} stars!")
                        st.rerun()
                    else:
                        show_error_message("Failed to submit rating")
            
            with col_watchlist:
                is_in_watchlist = db.is_in_watchlist(user['id'], movie_id)
                if is_in_watchlist:
                    if st.button("Remove from Watchlist", key=f"remove_watchlist_{movie_id}"):
                        if db.remove_from_watchlist(user['id'], movie_id):
                            show_success_message("Removed from watchlist!")
                            st.rerun()
                        else:
                            show_error_message("Failed to remove from watchlist")
                else:
                    if st.button("Add to Watchlist", key=f"add_watchlist_{movie_id}"):
                        if db.add_to_watchlist(user['id'], movie_id):
                            show_success_message("Added to watchlist!")
                            st.rerun()
                        else:
                            show_error_message("Failed to add to watchlist")
        
        # Plot
        if movie.get('plot'):
            st.markdown("---")
            st.subheader("Plot")
            st.write(movie['plot'])
        
        # User Recommendations
        st.markdown("---")
        st.subheader("User Recommendations")
        
        # Add recommendation form
        with st.expander("💡 Recommend this to others"):
            recommendation_text = st.text_area("Why do you recommend this?", placeholder="Share why others should watch this...")
            if st.button("Submit Recommendation", key=f"recommend_{movie_id}"):
                if recommendation_text.strip():
                    if db.add_user_recommendation(user['id'], movie_id, recommendation_text.strip()):
                        show_success_message("Recommendation added!")
                        st.rerun()
                    else:
                        show_error_message("Failed to add recommendation")
                else:
                    show_error_message("Please enter recommendation text")
        
        # Show existing recommendations
        recommendations_df = db.get_movie_recommendations(movie_id)
        if len(recommendations_df) > 0:
            for _, rec in recommendations_df.iterrows():
                with st.container():
                    col_user, col_vote = st.columns([4, 1])
                    
                    with col_user:
                        user_score = db.get_user_recommendation_score(rec['recommender_id'])
                        st.write(f"**{rec['username']}** (Score: {user_score})")
                        st.write(rec['recommendation_text'])
                        st.caption(f"👍 {rec['votes']} votes")
                    
                    with col_vote:
                        if rec['recommender_id'] == user['id']:
                            # User's own recommendation - show edit/delete
                            if st.button("✏️", key=f"edit_{rec['id']}", help="Edit"):
                                st.session_state[f"editing_{rec['id']}"] = True
                                st.rerun()
                            if st.button("🗑️", key=f"delete_{rec['id']}", help="Delete"):
                                if db.delete_user_recommendation(rec['id']):
                                    show_success_message("Recommendation deleted!")
                                    st.rerun()
                        else:
                            # Other user's recommendation - show vote buttons
                            if st.button("👍", key=f"up_{rec['id']}"):
                                if db.vote_recommendation(user['id'], rec['id'], 1):
                                    st.rerun()
                            if st.button("👎", key=f"down_{rec['id']}"):
                                if db.vote_recommendation(user['id'], rec['id'], -1):
                                    st.rerun()
                    
                    # Edit form for user's own recommendations
                    if rec['recommender_id'] == user['id'] and st.session_state.get(f"editing_{rec['id']}", False):
                        with st.form(f"edit_form_{rec['id']}"):
                            new_text = st.text_area("Edit recommendation:", value=rec['recommendation_text'])
                            col_save, col_cancel = st.columns(2)
                            with col_save:
                                if st.form_submit_button("Save"):
                                    if new_text.strip():
                                        if db.update_user_recommendation(rec['id'], new_text.strip()):
                                            show_success_message("Recommendation updated!")
                                            del st.session_state[f"editing_{rec['id']}"]
                                            st.rerun()
                                    else:
                                        show_error_message("Recommendation cannot be empty")
                            with col_cancel:
                                if st.form_submit_button("Cancel"):
                                    del st.session_state[f"editing_{rec['id']}"]
                                    st.rerun()
                    
                    st.markdown("---")
        else:
            st.info("No user recommendations yet. Be the first to recommend!")
        
        # Similar movies
        st.markdown("---")
        st.subheader("Similar Movies")
        
        try:
            movies_df = db.get_all_movies()
            content_recommender = ContentBasedRecommender()
            content_recommender.fit(movies_df)
            similar_movie_ids = content_recommender.recommend(movie_id, 6)
            
            if similar_movie_ids:
                cols = st.columns(3)
                for i, similar_id in enumerate(similar_movie_ids):
                    similar_movie = db.get_movie_by_id(similar_id)
                    if similar_movie:
                        with cols[i % 3]:
                            display_poster_with_fallback(similar_movie.get('poster_url', ''), similar_movie.get('title', ''), width=150, imdb_id=similar_movie.get('imdb_id', ''))
                            
                            st.write(f"**{similar_movie['title']}**")
                            if similar_movie['rating'] > 0:
                                st.write(f"⭐ {similar_movie['rating']:.1f}")
                            
                            if st.button("View", key=f"similar_{similar_id}"):
                                st.session_state.selected_movie = similar_id
                                st.rerun()
            else:
                st.info("No similar movies found.")
        except Exception as e:
            st.error(f"Error loading similar movies: {str(e)}")
        
        # Back button
        st.markdown("---")
        if st.button("⬅️ Back to Browse"):
            st.session_state.selected_movie = None
            st.rerun()
    
    else:
        st.error("Movie not found")
        if st.button("⬅️ Back to Browse"):
            st.session_state.selected_movie = None
            st.rerun()

else:
    # Browse movies page
    movies_df = db.get_all_movies()
    
    if len(movies_df) == 0:
        st.warning("No movies found. Please run setup.py to populate the database.")
        st.stop()
    
    # Filters
    st.subheader("🔍 Filters")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Content type filter
        content_type_options = ["All", "Movies", "TV Series"]
        content_type_filter = st.selectbox("Content Type", content_type_options)
    
    with col2:
        # Genre filter
        genres = get_unique_genres(movies_df)
        selected_genres = st.multiselect("Select Genres", genres)
    
    with col3:
        # Year filter
        min_year = int(movies_df['release_year'].min())
        max_year = datetime.now().year
        year_range = st.slider("Year Range", min_year, max_year, (min_year, max_year))
    
    with col4:
        # Sort options
        sort_options = {
            "Rating (High to Low)": ("rating", False),
            "Rating (Low to High)": ("rating", True),
            "Year (New to Old)": ("release_year", False),
            "Year (Old to New)": ("release_year", True),
            "Title (A-Z)": ("title", True),
            "Title (Z-A)": ("title", False)
        }
        sort_choice = st.selectbox("Sort by", list(sort_options.keys()))
        sort_column, ascending = sort_options[sort_choice]
    
    # Apply filters
    filtered_movies = movies_df.copy()
    
    # Content type filter
    if content_type_filter == "Movies":
        filtered_movies = filtered_movies[filtered_movies['content_type'] == 'movie']
    elif content_type_filter == "TV Series":
        filtered_movies = filtered_movies[filtered_movies['content_type'] == 'series']
    
    if selected_genres:
        filtered_movies = filter_movies_by_genre(filtered_movies, selected_genres)
    
    filtered_movies = filter_movies_by_year(filtered_movies, year_range)
    
    # Sort movies
    filtered_movies = filtered_movies.sort_values(sort_column, ascending=ascending)
    
    # Display results count
    content_label = "items" if content_type_filter == "All" else content_type_filter.lower()
    st.write(f"Found {len(filtered_movies)} {content_label}")
    
    # Pagination
    page_size = 12
    total_pages = get_total_pages(filtered_movies, page_size)
    current_page = st.session_state.browse_page_number
    
    if current_page > total_pages:
        st.session_state.browse_page_number = 1
        current_page = 1
    
    # Display pagination controls
    if total_pages > 1:
        create_pagination_controls(total_pages, current_page, "browse_page")
    
    # Get movies for current page
    page_movies = paginate_dataframe(filtered_movies, page_size, current_page)
    page_movies = page_movies.reset_index(drop=True)
    
    # Display movies in grid
    if len(page_movies) > 0:
        for row_start in range(0, len(page_movies), 4):
            cols = st.columns(4)
            row_movies = page_movies.iloc[row_start:row_start + 4]
            
            for col_idx, (_, movie) in enumerate(row_movies.iterrows()):
                with cols[col_idx]:
                    # Movie poster with title fallback
                    display_poster_with_fallback(
                        movie.get('poster_url', ''), 
                        movie.get('title', 'Unknown Title'), 
                        180,
                        movie.get('release_year', 0),
                        movie.get('imdb_id', '')
                    )
                    
                    st.write(f"**{movie.get('title', 'Unknown Title')}**")
                    
                    if movie.get('release_year'):
                        st.write(f"📅 {movie['release_year']}")
                    
                    rating = movie.get('rating', 0)
                    if rating and rating > 0:
                        st.write(f"⭐ {rating:.1f}")
                    
                    genres = movie.get('genres', '')
                    if genres:
                        genre_list = [g.strip() for g in genres.split(',')[:2]]
                        st.caption(', '.join(genre_list))
                    
                    if st.button("View Details", key=f"view_{movie.get('id', row_start * 4 + col_idx)}"):
                        st.session_state.selected_movie = int(movie['id'])
                        st.rerun()
    else:
        st.info("No movies match your filters. Try adjusting your search criteria.")
    
    # Display pagination controls at bottom too
    if total_pages > 1:
        st.markdown("---")
        create_pagination_controls(total_pages, current_page, "browse_page_bottom")