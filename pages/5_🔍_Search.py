import streamlit as st
from utils.auth import Auth
from utils.database import Database
from utils.helpers import load_css, display_star_rating, display_poster_with_fallback

st.set_page_config(page_title="Search Movies & Series", page_icon="🔍", layout="wide")
load_css()

auth = Auth()
user = auth.require_auth()
db = Database()

st.title("🔍 Search Movies & TV Series")

# Search input
if 'search_value' not in st.session_state:
    st.session_state.search_value = ""

col1, col2 = st.columns([3, 1])

with col1:
    search_query = st.text_input("Search for movies/series by title, actor, director, or genre", 
                               value=st.session_state.search_value,
                               placeholder="e.g., 'Tom Hanks', 'Action', 'Christopher Nolan'")

with col2:
    content_type_options = ["All", "Movies", "TV Series"]
    content_type_filter = st.selectbox("Content Type", content_type_options)

if search_query:
    # Perform search
    content_type = None
    if content_type_filter == "Movies":
        content_type = "movie"
    elif content_type_filter == "TV Series":
        content_type = "series"
    
    search_results = db.search_movies(search_query, content_type)
    
    if len(search_results) > 0:
        content_label = "items" if content_type_filter == "All" else content_type_filter.lower()
        st.write(f"Found **{len(search_results)}** {content_label} matching '{search_query}'")
        st.markdown("---")
        
        # Display search results in grid
        cols = st.columns(4)
        
        for row_start in range(0, len(search_results), 4):
            cols = st.columns(4)
            row_movies = search_results.iloc[row_start:row_start + 4]
            
            for col_idx, (_, movie) in enumerate(row_movies.iterrows()):
                with cols[col_idx]:
                    display_poster_with_fallback(
                        movie.get('poster_url', ''), 
                        movie.get('title', 'Unknown Title'), 
                        180
                    )
                    
                    st.write(f"**{movie['title']}**")
                    st.write(f"📅 {movie['release_year']}")
                    
                    if movie['rating'] > 0:
                        st.write(f"⭐ {movie['rating']:.1f}")
                    
                    if movie.get('genres'):
                        genres = movie['genres'].split(',')[:2]
                        st.caption(', '.join([g.strip() for g in genres]))
                    
                    if st.button("View Details", key=f"search_view_{movie['id']}"):
                        st.session_state.selected_movie = int(movie['id'])
                        st.switch_page("pages/2_🎬_Browse.py")
    else:
        content_label = "items" if content_type_filter == "All" else content_type_filter.lower()
        st.info(f"No {content_label} found matching '{search_query}'. Try different keywords.")

else:
    # Show popular searches or suggestions
    st.subheader("💡 Popular Searches")
    
    # Get some sample genres and directors for suggestions
    movies_df = db.get_all_movies()
    
    if len(movies_df) > 0:
        # Popular genres
        all_genres = []
        for genres_str in movies_df['genres'].dropna():
            genres = [genre.strip() for genre in genres_str.split(',')]
            all_genres.extend(genres)
        
        from collections import Counter
        popular_genres = Counter(all_genres).most_common(6)
        
        st.write("**Popular Genres:**")
        genre_cols = st.columns(3)
        for i, (genre, count) in enumerate(popular_genres):
            with genre_cols[i % 3]:
                if st.button(f"{genre} ({count})", key=f"genre_{genre}"):
                    st.session_state.search_value = genre
                    st.rerun()
        
        st.markdown("---")
        
        # Popular directors
        directors = movies_df['director'].dropna().value_counts().head(6)
        
        st.write("**Popular Directors:**")
        director_cols = st.columns(2)
        for i, (director, count) in enumerate(directors.items()):
            with director_cols[i % 2]:
                if st.button(f"{director} ({count})", key=f"director_{director}"):
                    st.session_state.search_value = director
                    st.rerun()
    
    st.markdown("---")
    st.subheader("🎯 Search Tips")
    st.write("""
    - Search by **movie title**: "The Dark Knight", "Inception"
    - Search by **actor**: "Leonardo DiCaprio", "Tom Hanks"
    - Search by **director**: "Christopher Nolan", "Martin Scorsese"
    - Search by **genre**: "Action", "Comedy", "Drama"
    - Use partial matches: "Dark" will find "The Dark Knight"
    """)

# Quick actions
st.markdown("---")
st.subheader("Quick Actions")
col1, col2 = st.columns(2)

with col1:
    if st.button("🎬 Browse All Movies", use_container_width=True):
        st.switch_page("pages/2_🎬_Browse.py")

with col2:
    if st.button("🏠 Back to Home", use_container_width=True):
        st.switch_page("Movie_Recommendation_System.py")