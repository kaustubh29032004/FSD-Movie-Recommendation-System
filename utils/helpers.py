import streamlit as st
import pandas as pd
from typing import List, Dict
import base64
import urllib.parse
import requests
import os
from dotenv import load_dotenv

load_dotenv()
WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_HEADERS = {"User-Agent": "MovieRecommendationSystem/1.0 (educational project)"}


@st.cache_data(ttl=86400)
def fetch_imdb_poster(title: str, imdb_id: str = "") -> str:
    """Fetch poster from IMDB Autocomplete API, cached for 24h."""
    try:
        query = urllib.parse.quote(title.lower())
        url = f"https://v3.sg.media-imdb.com/suggestion/x/{query}.json"
        res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
        
        if res.status_code == 200:
            data = res.json()
            # 1. Try exact IMDB ID match
            if imdb_id:
                for item in data.get('d', []):
                    if item.get('id') == imdb_id and 'i' in item:
                        return item['i']['imageUrl']
            
            # 2. Fallback to first valid movie result
            for item in data.get('d', []):
                if 'i' in item and str(item.get('id', '')).startswith('tt'):
                    return item['i']['imageUrl']
    except Exception:
        pass
    return ""

def create_fallback_poster(title: str, width: int = 300, height: int = 450) -> str:
    """Create fallback poster URL with movie title"""
    encoded_title = urllib.parse.quote_plus(title[:30])
    return f"https://placehold.co/{width}x{height}/4169e1/ffffff?text={encoded_title}"

def display_poster_with_fallback(poster_url: str, title: str, width: int = 180, year: int = 0, imdb_id: str = ""):
    """Display poster — tries stored URL, then IMDB live fetch, then placeholder."""
    url = poster_url

    if not url or "placehold" in url or "placeholder.com" in url:
        url = fetch_imdb_poster(title, imdb_id)

    if url:
        try:
            st.image(url, width=width)
            return
        except Exception:
            pass

    st.image(create_fallback_poster(title, width, int(width * 1.5)), width=width)

def display_star_rating(rating: float, max_rating: int = 5) -> str:
    """Display star rating as string"""
    full_stars = int(rating)
    half_star = 1 if rating - full_stars >= 0.5 else 0
    empty_stars = max_rating - full_stars - half_star
    
    stars = "★" * full_stars + "☆" * half_star + "☆" * empty_stars
    return f"{stars} ({rating:.1f})"

def create_movie_card(movie: Dict, show_rating: bool = True, show_genres: bool = True):
    """Create a movie card display"""
    with st.container():
        col1, col2 = st.columns([1, 3])
        
        with col1:
            try:
                poster = movie.get('poster_url', '')
                if not poster or "placehold" in poster:
                    poster = fetch_imdb_poster(movie.get('title', ''), movie.get('imdb_id', ''))
                if poster:
                    st.image(poster, width=120)
                else:
                    st.image(create_fallback_poster(movie.get('title', 'Movie'), 120, 180), width=120)
            except:
                st.image(create_fallback_poster(movie.get('title', 'Movie'), 120, 180), width=120)
        
        with col2:
            st.subheader(movie['title'])
            if movie.get('release_year'):
                st.caption(f"Year: {movie['release_year']}")
            
            if show_rating and movie.get('rating', 0) > 0:
                st.write(display_star_rating(movie['rating']))
            
            if show_genres and movie.get('genres'):
                genres = movie['genres'].split(',')[:3]  # Show first 3 genres
                genre_tags = " ".join([f"`{genre.strip()}`" for genre in genres])
                st.write(genre_tags)
            
            if movie.get('plot'):
                plot = movie['plot'][:150] + "..." if len(movie['plot']) > 150 else movie['plot']
                st.write(plot)

def create_star_rating_input(current_rating: float = 0, key: str = "rating") -> float:
    """Create interactive star rating input"""
    rating = st.select_slider(
        "Your Rating",
        options=[1, 2, 3, 4, 5],
        value=int(current_rating) if current_rating > 0 else 1,
        format_func=lambda x: "★" * x + "☆" * (5-x),
        key=key
    )
    return float(rating)

def filter_movies_by_genre(movies_df: pd.DataFrame, selected_genres: List[str]) -> pd.DataFrame:
    """Filter movies by selected genres"""
    if not selected_genres:
        return movies_df
    
    filtered_movies = movies_df[
        movies_df['genres'].str.contains('|'.join(selected_genres), case=False, na=False)
    ]
    return filtered_movies

def filter_movies_by_year(movies_df: pd.DataFrame, year_range: tuple) -> pd.DataFrame:
    """Filter movies by year range"""
    return movies_df[
        (movies_df['release_year'] >= year_range[0]) & 
        (movies_df['release_year'] <= year_range[1])
    ]

def get_unique_genres(movies_df: pd.DataFrame) -> List[str]:
    """Get list of unique genres from movies"""
    all_genres = []
    for genres_str in movies_df['genres'].dropna():
        genres = [genre.strip() for genre in genres_str.split(',')]
        all_genres.extend(genres)
    
    return sorted(list(set(all_genres)))

def paginate_dataframe(df: pd.DataFrame, page_size: int = 20, page_number: int = 1) -> pd.DataFrame:
    """Paginate DataFrame"""
    start_idx = (page_number - 1) * page_size
    end_idx = start_idx + page_size
    return df.iloc[start_idx:end_idx]

def get_total_pages(df: pd.DataFrame, page_size: int = 20) -> int:
    """Get total number of pages"""
    return (len(df) - 1) // page_size + 1

def create_pagination_controls(total_pages: int, current_page: int, key: str = "page"):
    """Create pagination controls"""
    col1, col2, col3, col4, col5 = st.columns([1, 1, 2, 1, 1])
    
    with col1:
        if st.button("⏮️ First", disabled=current_page <= 1, key=f"{key}_first"):
            st.session_state.browse_page_number = 1
            st.rerun()
    
    with col2:
        if st.button("◀️ Prev", disabled=current_page <= 1, key=f"{key}_prev"):
            st.session_state.browse_page_number = current_page - 1
            st.rerun()
    
    with col3:
        st.write(f"Page {current_page} of {total_pages}")
    
    with col4:
        if st.button("Next ▶️", disabled=current_page >= total_pages, key=f"{key}_next"):
            st.session_state.browse_page_number = current_page + 1
            st.rerun()
    
    with col5:
        if st.button("Last ⏭️", disabled=current_page >= total_pages, key=f"{key}_last"):
            st.session_state.browse_page_number = total_pages
            st.rerun()

def load_css():
    """Load custom CSS"""
    st.markdown("""
    <style>
    /* Global Background and Text */
    .stApp {
        background: linear-gradient(135deg, #090a0f 0%, #1a1c29 100%);
        color: #e2e8f0;
        font-family: 'Inter', 'Roboto', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6, .st-emotion-cache-10trblm {
        color: #ffffff !important;
        letter-spacing: -0.5px;
    }
    
    /* Metrics */
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #00f2fe, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    div[data-testid="stMetricLabel"] {
        font-size: 1rem;
        color: #94a3b8 !important;
        font-weight: 500;
    }
    
    /* Movie Cards Elements styling overrides */
    .movie-card {
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px;
        margin: 15px 0;
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
    }
    
    .movie-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 40px rgba(79, 172, 254, 0.2);
        border-color: rgba(79, 172, 254, 0.4);
    }
    
    .genre-tag {
        background: linear-gradient(135deg, rgba(79, 172, 254, 0.2) 0%, rgba(0, 242, 254, 0.2) 100%);
        color: #4facfe;
        border: 1px solid rgba(79, 172, 254, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
        margin: 3px;
        display: inline-block;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    div[data-testid="stImage"] img {
        border-radius: 12px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.4);
        transition: transform 0.4s ease;
    }
    
    div[data-testid="stImage"] img:hover {
        transform: scale(1.03);
    }
    
    .rating-stars {
        color: #ffd700;
        font-size: 18px;
        text-shadow: 0 0 10px rgba(255,215,0,0.3);
    }
    
    .movie-title {
        color: #ffffff;
        font-weight: 700;
        margin-bottom: 8px;
        font-size: 1.2rem;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.8) !important;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 24px;
        border: none;
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(79, 172, 254, 0.3);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(79, 172, 254, 0.5);
    }
    
    .stButton > button:active {
        transform: translateY(1px);
    }
    
    /* Inputs */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > div {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: white !important;
        border-radius: 12px;
    }
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > div:focus {
        border-color: #4facfe !important;
        box-shadow: 0 0 0 1px #4facfe !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent;
        gap: 20px;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        color: #4facfe !important;
        border-bottom-color: #4facfe !important;
    }
    </style>
    """, unsafe_allow_html=True)

def show_success_message(message: str):
    """Show success message"""
    st.success(f"✅ {message}")

def show_error_message(message: str):
    """Show error message"""
    st.error(f"❌ {message}")

def show_info_message(message: str):
    """Show info message"""
    st.info(f"ℹ️ {message}")

def format_movie_details(movie: Dict) -> str:
    """Format movie details for display"""
    details = []
    
    if movie.get('director'):
        details.append(f"**Director:** {movie['director']}")
    
    if movie.get('actors'):
        actors = movie['actors'][:100] + "..." if len(movie['actors']) > 100 else movie['actors']
        details.append(f"**Cast:** {actors}")
    
    if movie.get('genres'):
        details.append(f"**Genres:** {movie['genres']}")
    
    if movie.get('release_year'):
        details.append(f"**Year:** {movie['release_year']}")
    
    return "\n\n".join(details)