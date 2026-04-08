import sqlite3
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import os


class Database:
    def __init__(self, db_path: str = "data/movies.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.create_tables()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def create_tables(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Movies table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    genres TEXT,
                    director TEXT,
                    actors TEXT,
                    plot TEXT,
                    release_year INTEGER,
                    rating REAL DEFAULT 0.0,
                    poster_url TEXT,
                    imdb_id TEXT,
                    content_type TEXT DEFAULT 'movie'
                )
            ''')

            # Add content_type column if missing
            cursor.execute("PRAGMA table_info(movies)")
            columns = [column[1] for column in cursor.fetchall()]
            if 'content_type' not in columns:
                cursor.execute("ALTER TABLE movies ADD COLUMN content_type TEXT DEFAULT 'movie'")
            
            # Add watch_status table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS watch_status (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    movie_id INTEGER,
                    status TEXT DEFAULT 'will_watch',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (movie_id) REFERENCES movies (id),
                    UNIQUE(user_id, movie_id)
                )
            ''')
            
            # Add user recommendations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_recommendations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recommender_id INTEGER,
                    movie_id INTEGER,
                    recommendation_text TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (recommender_id) REFERENCES users (id),
                    FOREIGN KEY (movie_id) REFERENCES movies (id)
                )
            ''')
            
            # Add recommendation votes table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recommendation_votes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    voter_id INTEGER,
                    recommendation_id INTEGER,
                    vote INTEGER CHECK(vote IN (1, -1)),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (voter_id) REFERENCES users (id),
                    FOREIGN KEY (recommendation_id) REFERENCES user_recommendations (id),
                    UNIQUE(voter_id, recommendation_id)
                )
            ''')
            
            # Ratings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ratings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    movie_id INTEGER,
                    rating REAL NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (movie_id) REFERENCES movies (id),
                    UNIQUE(user_id, movie_id)
                )
            ''')
            
            # Watchlist table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS watchlist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    movie_id INTEGER,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (movie_id) REFERENCES movies (id),
                    UNIQUE(user_id, movie_id)
                )
            ''')
            
            # Reviews table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    movie_id INTEGER,
                    review_text TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (movie_id) REFERENCES movies (id)
                )
            ''')
            
            conn.commit()
    
    # ======================================================
    # USER MANAGEMENT
    # ======================================================
    def add_user(self, username: str, email: str, password_hash: str) -> bool:
        """Add new user"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                    (username, email, password_hash)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, email, password_hash FROM users WHERE username = ?",
                (username,)
            )
            row = cursor.fetchone()
            if row:
                return {
                    'id': row[0],
                    'username': row[1],
                    'email': row[2],
                    'password_hash': row[3]
                }
        return None
    
    def get_user_by_username_or_email(self, username_or_email: str) -> Optional[Dict]:
        """Get user by username or email"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, email, password_hash FROM users WHERE username = ? OR email = ?",
                (username_or_email, username_or_email)
            )
            row = cursor.fetchone()
            if row:
                return {
                    'id': row[0],
                    'username': row[1],
                    'email': row[2],
                    'password_hash': row[3]
                }
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username, email, password_hash FROM users WHERE id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            if row:
                return {
                    'id': row[0],
                    'username': row[1],
                    'email': row[2],
                    'password_hash': row[3]
                }
        return None

    # ======================================================
    # MOVIE MANAGEMENT
    # ======================================================
    def add_movie(self, title: str, genres: str = "", director: str = "", 
                  actors: str = "", plot: str = "", release_year: int = 0,
                  poster_url: str = "", imdb_id: str = "", content_type: str = "movie") -> int:
        """Add movie/series to database (avoid duplicates)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Prevent duplicates (same title + content type)
            cursor.execute(
                "SELECT id FROM movies WHERE title = ? AND content_type = ?",
                (title, content_type)
            )
            existing = cursor.fetchone()
            if existing:
                return existing[0]

            cursor.execute('''
                INSERT INTO movies (title, genres, director, actors, plot, release_year, poster_url, imdb_id, content_type)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, genres, director, actors, plot, release_year, poster_url, imdb_id, content_type))
            conn.commit()
            return cursor.lastrowid

    def get_all_movies(self, content_type: Optional[str] = None) -> pd.DataFrame:
        """Get all movies or series"""
        with self.get_connection() as conn:
            if content_type:
                return pd.read_sql_query(
                    "SELECT * FROM movies WHERE content_type = ? ORDER BY rating DESC",
                    conn, params=[content_type]
                )
            return pd.read_sql_query("SELECT * FROM movies ORDER BY rating DESC", conn)

    def get_content_by_category(self, category: str) -> pd.DataFrame:
        """Get all movies or series by content type"""
        with self.get_connection() as conn:
            sql = "SELECT * FROM movies WHERE content_type = ? ORDER BY rating DESC"
            return pd.read_sql_query(sql, conn, params=[category])

    def get_movie_by_id(self, movie_id: int) -> Optional[Dict]:
        """Get single movie"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM movies WHERE id = ?", (movie_id,))
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
        return None

    def search_movies(self, query: str, content_type: Optional[str] = None) -> pd.DataFrame:
        """Search by title, director, actors, or genres"""
        with self.get_connection() as conn:
            pattern = f"%{query}%"
            if content_type:
                sql = '''
                    SELECT * FROM movies 
                    WHERE (title LIKE ? OR actors LIKE ? OR director LIKE ? OR genres LIKE ?)
                    AND content_type = ?
                    ORDER BY rating DESC
                '''
                return pd.read_sql_query(sql, conn, params=[pattern, pattern, pattern, pattern, content_type])
            else:
                sql = '''
                    SELECT * FROM movies 
                    WHERE title LIKE ? OR actors LIKE ? OR director LIKE ? OR genres LIKE ?
                    ORDER BY rating DESC
                '''
                return pd.read_sql_query(sql, conn, params=[pattern, pattern, pattern, pattern])

    # ======================================================
    # RATING MANAGEMENT
    # ======================================================
    def add_rating(self, user_id: int, movie_id: int, rating: float) -> bool:
        """Add or update user rating"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO ratings (user_id, movie_id, rating)
                    VALUES (?, ?, ?)
                ''', (user_id, movie_id, rating))
                conn.commit()
                self.update_movie_average_rating(movie_id)
                return True
        except:
            return False

    def get_user_ratings(self, user_id: int) -> pd.DataFrame:
        """Get all ratings by user"""
        with self.get_connection() as conn:
            sql = '''
                SELECT r.*, m.title, m.poster_url, m.release_year
                FROM ratings r
                JOIN movies m ON r.movie_id = m.id
                WHERE r.user_id = ?
                ORDER BY r.timestamp DESC
            '''
            return pd.read_sql_query(sql, conn, params=[user_id])

    def get_user_rating(self, user_id: int, movie_id: int) -> Optional[float]:
        """Get user's rating for a specific movie"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT rating FROM ratings WHERE user_id = ? AND movie_id = ?",
                (user_id, movie_id)
            )
            row = cursor.fetchone()
            return row[0] if row else None

    def get_all_ratings(self) -> pd.DataFrame:
        """Get all ratings for collaborative filtering"""
        with self.get_connection() as conn:
            return pd.read_sql_query("SELECT * FROM ratings", conn)

    def get_movie_ratings(self, movie_id: int) -> pd.DataFrame:
        """Get all ratings for a movie"""
        with self.get_connection() as conn:
            sql = '''
                SELECT r.*, u.username
                FROM ratings r
                JOIN users u ON r.user_id = u.id
                WHERE r.movie_id = ?
                ORDER BY r.timestamp DESC
            '''
            return pd.read_sql_query(sql, conn, params=[movie_id])

    def update_movie_average_rating(self, movie_id: int):
        """Recalculate average rating"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE movies 
                SET rating = (SELECT AVG(rating) FROM ratings WHERE movie_id = ?)
                WHERE id = ?
            ''', (movie_id, movie_id))
            conn.commit()

    # ======================================================
    # WATCHLIST MANAGEMENT
    # ======================================================
    def add_to_watchlist(self, user_id: int, movie_id: int) -> bool:
        """Add movie to watchlist"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO watchlist (user_id, movie_id) VALUES (?, ?)", (user_id, movie_id))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def remove_from_watchlist(self, user_id: int, movie_id: int) -> bool:
        """Remove movie from watchlist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM watchlist WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
            conn.commit()
            return cursor.rowcount > 0

    def get_watchlist(self, user_id: int) -> pd.DataFrame:
        """Get user's watchlist"""
        with self.get_connection() as conn:
            sql = '''
                SELECT w.*, m.title, m.poster_url, m.rating, m.genres, m.release_year
                FROM watchlist w
                JOIN movies m ON w.movie_id = m.id
                WHERE w.user_id = ?
                ORDER BY w.added_at DESC
            '''
            return pd.read_sql_query(sql, conn, params=[user_id])

    def is_in_watchlist(self, user_id: int, movie_id: int) -> bool:
        """Check if in watchlist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM watchlist WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
            return cursor.fetchone() is not None
    
    # ======================================================
    # WATCH STATUS MANAGEMENT
    # ======================================================
    def set_watch_status(self, user_id: int, movie_id: int, status: str) -> bool:
        """Set watch status (will_watch, watching, watched)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO watch_status (user_id, movie_id, status, updated_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ''', (user_id, movie_id, status))
                conn.commit()
                return True
        except:
            return False
    
    def get_watch_status(self, user_id: int, movie_id: int) -> Optional[str]:
        """Get user's watch status for a movie"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT status FROM watch_status WHERE user_id = ? AND movie_id = ?",
                (user_id, movie_id)
            )
            row = cursor.fetchone()
            return row[0] if row else None
    
    def get_movies_by_watch_status(self, user_id: int, status: str) -> pd.DataFrame:
        """Get movies by watch status"""
        with self.get_connection() as conn:
            sql = '''
                SELECT m.*, ws.status, ws.updated_at
                FROM movies m
                JOIN watch_status ws ON m.id = ws.movie_id
                WHERE ws.user_id = ? AND ws.status = ?
                ORDER BY ws.updated_at DESC
            '''
            return pd.read_sql_query(sql, conn, params=[user_id, status])
    
    # ======================================================
    # USER RECOMMENDATIONS
    # ======================================================
    def add_user_recommendation(self, recommender_id: int, movie_id: int, text: str) -> bool:
        """Add user recommendation"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO user_recommendations (recommender_id, movie_id, recommendation_text)
                    VALUES (?, ?, ?)
                ''', (recommender_id, movie_id, text))
                conn.commit()
                return True
        except:
            return False
    
    def update_user_recommendation(self, recommendation_id: int, text: str) -> bool:
        """Update user recommendation text"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE user_recommendations 
                    SET recommendation_text = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (text, recommendation_id))
                conn.commit()
                return cursor.rowcount > 0
        except:
            return False
    
    def delete_user_recommendation(self, recommendation_id: int) -> bool:
        """Delete user recommendation"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM user_recommendations WHERE id = ?', (recommendation_id,))
                conn.commit()
                return cursor.rowcount > 0
        except:
            return False
    
    def vote_recommendation(self, voter_id: int, recommendation_id: int, vote: int) -> bool:
        """Vote on recommendation (1 for upvote, -1 for downvote)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO recommendation_votes (voter_id, recommendation_id, vote)
                    VALUES (?, ?, ?)
                ''', (voter_id, recommendation_id, vote))
                conn.commit()
                return True
        except:
            return False
    
    def get_user_recommendation_score(self, user_id: int) -> int:
        """Get user's total recommendation score"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COALESCE(SUM(rv.vote), 0) as score
                FROM user_recommendations ur
                LEFT JOIN recommendation_votes rv ON ur.id = rv.recommendation_id
                WHERE ur.recommender_id = ?
            ''', (user_id,))
            return cursor.fetchone()[0]
    
    def get_movie_recommendations(self, movie_id: int) -> pd.DataFrame:
        """Get all user recommendations for a movie"""
        with self.get_connection() as conn:
            sql = '''
                SELECT ur.*, u.username, 
                       COALESCE(SUM(rv.vote), 0) as votes,
                       COUNT(rv.vote) as vote_count
                FROM user_recommendations ur
                JOIN users u ON ur.recommender_id = u.id
                LEFT JOIN recommendation_votes rv ON ur.id = rv.recommendation_id
                WHERE ur.movie_id = ?
                GROUP BY ur.id
                ORDER BY votes DESC, ur.created_at DESC
            '''
            return pd.read_sql_query(sql, conn, params=[movie_id])
    
    def get_top_recommenders(self, limit: int = 10) -> pd.DataFrame:
        """Get users with highest recommendation scores"""
        with self.get_connection() as conn:
            sql = '''
                SELECT u.id, u.username, 
                       COALESCE(SUM(rv.vote), 0) as total_score,
                       COUNT(DISTINCT ur.id) as total_recommendations
                FROM users u
                LEFT JOIN user_recommendations ur ON u.id = ur.recommender_id
                LEFT JOIN recommendation_votes rv ON ur.id = rv.recommendation_id
                GROUP BY u.id
                HAVING total_recommendations > 0
                ORDER BY total_score DESC, total_recommendations DESC
                LIMIT ?
            '''
            return pd.read_sql_query(sql, conn, params=[limit])

    # ======================================================
    # ANALYTICS
    # ======================================================
    def get_top_rated_movies(self, limit: int = 20, content_type: Optional[str] = None) -> pd.DataFrame:
        """Top-rated movies/series"""
        with self.get_connection() as conn:
            if content_type:
                sql = '''
                    SELECT m.*, COUNT(r.id) AS rating_count
                    FROM movies m
                    LEFT JOIN ratings r ON m.id = r.movie_id
                    WHERE m.rating > 0 AND m.content_type = ?
                    GROUP BY m.id
                    ORDER BY m.rating DESC, rating_count DESC
                    LIMIT ?
                '''
                return pd.read_sql_query(sql, conn, params=[content_type, limit])
            else:
                sql = '''
                    SELECT m.*, COUNT(r.id) AS rating_count
                    FROM movies m
                    LEFT JOIN ratings r ON m.id = r.movie_id
                    WHERE m.rating > 0
                    GROUP BY m.id
                    ORDER BY m.rating DESC, rating_count DESC
                    LIMIT ?
                '''
                return pd.read_sql_query(sql, conn, params=[limit])

    def get_user_stats(self, user_id: int) -> Dict:
        """Get user statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM ratings WHERE user_id = ?", (user_id,))
            total_ratings = cursor.fetchone()[0]
            
            cursor.execute("SELECT AVG(rating) FROM ratings WHERE user_id = ?", (user_id,))
            avg_rating = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT COUNT(*) FROM watchlist WHERE user_id = ?", (user_id,))
            watchlist_count = cursor.fetchone()[0]
            
            return {
                'total_ratings': total_ratings,
                'avg_rating': round(avg_rating, 2),
                'watchlist_count': watchlist_count
            }