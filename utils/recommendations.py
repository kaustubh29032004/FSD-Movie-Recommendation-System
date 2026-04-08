import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple
import warnings
warnings.filterwarnings('ignore')

class ContentBasedRecommender:
    def __init__(self):
        self.tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
        self.cosine_sim = None
        self.movies_df = None
        self.indices = None
    
    def fit(self, movies_df: pd.DataFrame):
        """Prepare TF-IDF matrix and cosine similarity"""
        self.movies_df = movies_df.copy()
        
        # Combine features for content-based filtering
        self.movies_df['content'] = (
            self.movies_df['genres'].fillna('') + ' ' +
            self.movies_df['director'].fillna('') + ' ' +
            self.movies_df['actors'].fillna('') + ' ' +
            self.movies_df['plot'].fillna('')
        )
        
        # Create TF-IDF matrix
        tfidf_matrix = self.tfidf.fit_transform(self.movies_df['content'])
        
        # Compute cosine similarity
        self.cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
        
        # Create indices mapping
        self.indices = pd.Series(self.movies_df.index, index=self.movies_df['id']).drop_duplicates()
    
    def recommend(self, movie_id: int, n: int = 10) -> List[int]:
        """Get similar movies based on content"""
        if self.cosine_sim is None or movie_id not in self.indices:
            return []
        
        # Get movie index
        idx = self.indices[movie_id]
        
        # Get similarity scores
        sim_scores = list(enumerate(self.cosine_sim[idx]))
        
        # Sort by similarity
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        
        # Get top N similar movies (excluding the movie itself)
        sim_scores = sim_scores[1:n+1]
        
        # Get movie indices
        movie_indices = [i[0] for i in sim_scores]
        
        # Return movie IDs
        return self.movies_df.iloc[movie_indices]['id'].tolist()

class CollaborativeRecommender:
    def __init__(self):
        self.user_item_matrix = None
        self.item_similarity = None
        self.user_similarity = None
        self.ratings_df = None
    
    def fit(self, ratings_df: pd.DataFrame):
        """Prepare user-item matrix and similarity matrices"""
        self.ratings_df = ratings_df.copy()
        
        # Create user-item matrix
        self.user_item_matrix = ratings_df.pivot_table(
            index='user_id', 
            columns='movie_id', 
            values='rating'
        ).fillna(0)
        
        # Calculate item-item similarity
        if len(self.user_item_matrix.columns) > 1:
            self.item_similarity = cosine_similarity(self.user_item_matrix.T)
        
        # Calculate user-user similarity
        if len(self.user_item_matrix.index) > 1:
            self.user_similarity = cosine_similarity(self.user_item_matrix)
    
    def recommend_user_based(self, user_id: int, n: int = 10) -> List[int]:
        """User-based collaborative filtering"""
        if self.user_similarity is None or user_id not in self.user_item_matrix.index:
            return []
        
        user_idx = list(self.user_item_matrix.index).index(user_id)
        user_similarities = self.user_similarity[user_idx]
        
        # Find similar users
        similar_users = np.argsort(user_similarities)[::-1][1:6]  # Top 5 similar users
        
        # Get movies rated by similar users but not by current user
        user_movies = set(self.user_item_matrix.loc[user_id][self.user_item_matrix.loc[user_id] > 0].index)
        recommendations = []
        
        for similar_user_idx in similar_users:
            similar_user_id = self.user_item_matrix.index[similar_user_idx]
            similar_user_movies = self.user_item_matrix.loc[similar_user_id]
            
            # Get highly rated movies by similar user
            highly_rated = similar_user_movies[similar_user_movies >= 4.0]
            for movie_id in highly_rated.index:
                if movie_id not in user_movies and movie_id not in recommendations:
                    recommendations.append(movie_id)
                    if len(recommendations) >= n:
                        break
            
            if len(recommendations) >= n:
                break
        
        return recommendations[:n]
    
    def recommend_item_based(self, user_id: int, n: int = 10) -> List[int]:
        """Item-based collaborative filtering"""
        if self.item_similarity is None or user_id not in self.user_item_matrix.index:
            return []
        
        user_ratings = self.user_item_matrix.loc[user_id]
        user_movies = user_ratings[user_ratings > 0]
        
        if len(user_movies) == 0:
            return []
        
        # Calculate weighted scores for all movies
        scores = {}
        for movie_id in self.user_item_matrix.columns:
            if movie_id in user_movies.index:
                continue
            
            movie_idx = list(self.user_item_matrix.columns).index(movie_id)
            score = 0
            weight_sum = 0
            
            for rated_movie_id, rating in user_movies.items():
                rated_movie_idx = list(self.user_item_matrix.columns).index(rated_movie_id)
                similarity = self.item_similarity[movie_idx][rated_movie_idx]
                
                if similarity > 0:
                    score += similarity * rating
                    weight_sum += similarity
            
            if weight_sum > 0:
                scores[movie_id] = score / weight_sum
        
        # Sort and return top N
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [movie_id for movie_id, _ in sorted_scores[:n]]

class HybridRecommender:
    def __init__(self):
        self.content_recommender = ContentBasedRecommender()
        self.collaborative_recommender = CollaborativeRecommender()
        self.content_weight = 0.4
        self.collaborative_weight = 0.6
    
    def fit(self, movies_df: pd.DataFrame, ratings_df: pd.DataFrame):
        """Fit both recommenders"""
        self.content_recommender.fit(movies_df)
        if len(ratings_df) > 0:
            self.collaborative_recommender.fit(ratings_df)
    
    def recommend(self, user_id: int, movies_df: pd.DataFrame, n: int = 10, exclude_ids: List[int] = None) -> List[Dict]:
        """Hybrid recommendation combining both methods"""
        recommendations = []
        
        # Filter out excluded movies
        if exclude_ids:
            movies_df = movies_df[~movies_df['id'].isin(exclude_ids)]
        
        # Get user's rated movies to find similar content
        user_ratings = self.collaborative_recommender.ratings_df
        if user_ratings is not None:
            user_movies = user_ratings[user_ratings['user_id'] == user_id]
        else:
            user_movies = pd.DataFrame()
        
        # Content-based recommendations
        content_recs = []
        if len(user_movies) > 0:
            # Get recommendations based on highly rated movies
            highly_rated = user_movies[user_movies['rating'] >= 4.0]
            for _, row in highly_rated.iterrows():
                similar_movies = self.content_recommender.recommend(row['movie_id'], 5)
                content_recs.extend(similar_movies)
        
        # Collaborative filtering recommendations
        collab_recs = []
        try:
            collab_recs = self.collaborative_recommender.recommend_user_based(user_id, n)
            if len(collab_recs) < n//2:
                collab_recs.extend(self.collaborative_recommender.recommend_item_based(user_id, n))
        except:
            pass
        
        # Combine recommendations
        all_recs = {}
        
        # Add content-based with weight
        for movie_id in content_recs[:n]:
            if movie_id in all_recs:
                all_recs[movie_id] += self.content_weight
            else:
                all_recs[movie_id] = self.content_weight
        
        # Add collaborative with weight
        for movie_id in collab_recs[:n]:
            if movie_id in all_recs:
                all_recs[movie_id] += self.collaborative_weight
            else:
                all_recs[movie_id] = self.collaborative_weight
        
        # Sort by combined score
        sorted_recs = sorted(all_recs.items(), key=lambda x: x[1], reverse=True)
        
        # Get movie details (exclude watched movies)
        for movie_id, score in sorted_recs[:n]:
            if exclude_ids and movie_id in exclude_ids:
                continue
            movie = movies_df[movies_df['id'] == movie_id]
            if not movie.empty:
                movie_dict = movie.iloc[0].to_dict()
                movie_dict['recommendation_score'] = score
                recommendations.append(movie_dict)
        
        return recommendations
    
    def handle_cold_start(self, movies_df: pd.DataFrame, n: int = 10, exclude_ids: List[int] = None) -> List[Dict]:
        """Handle new users with no ratings"""
        # Filter out excluded movies
        if exclude_ids:
            movies_df = movies_df[~movies_df['id'].isin(exclude_ids)]
        
        # Get mix of top-rated movies and series
        top_movies = movies_df[movies_df['content_type'] == 'movie'].nlargest(n//2, 'rating')
        top_series = movies_df[movies_df['content_type'] == 'series'].nlargest(n//2, 'rating')
        
        # Combine and shuffle
        combined = pd.concat([top_movies, top_series]).sample(frac=1).head(n)
        return [row.to_dict() for _, row in combined.iterrows()]