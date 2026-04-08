# 🎬 Movie Recommendation System

A complete movie recommendation system built with Python and Streamlit, featuring content-based, collaborative, and hybrid recommendation algorithms.

## 🚀 Features

- **User Authentication**: Secure login/register with bcrypt password hashing
- **Expansive Database**: Hosts exactly 400 titles (200 Blockbuster Movies and 200 Top TV Series featuring active 2026 catalogs)
- **Dynamic Posters**: Connects with IMDB Autocomplete APIs to fetch the highest quality movie and series posters seamlessly without API Keys
- **Movie & TV Browsing**: Browse titles with filtering by medium (movies/series), genre, year, and sorting options
- **Search Functionality**: Search all movies and shows by title, actor, director, or genre
- **Rating System**: Rate content on a 1-5 star scale
- **Watchlist**: Add/remove content from your personal watchlist
- **Personalized Recommendations**: Three robust recommendation algorithms:
  - Content-based filtering (TF-IDF + Cosine similarity)
  - Collaborative filtering (User-based and Item-based)
  - Hybrid approach combining both methods
- **User Profile**: View statistics, rating distribution, and favorite genres
- **Premium UI Environment**: Custom FSD-Lab-Ready Dark Mode interface utilizing Glassmorphism and active CSS micro-animations

## 🛠️ Technology Stack

- **Frontend**: Streamlit (Pure Python web interface)
- **Backend**: Python with SQLite database
- **Database**: SQLite with SQLAlchemy
- **ML Libraries**: scikit-learn, pandas, numpy
- **Visualization**: Plotly, Matplotlib
- **Authentication**: bcrypt for password hashing

## 📁 Project Structure

```
movie-recommendation-system/
├── Movie_Recommendation_System.py  # Main Streamlit application
├── pages/                          # Streamlit pages
│   ├── 1_🏠_Home.py               # Home page
│   ├── 2_🎬_Browse.py             # Browse movies
│   ├── 3_📋_Watchlist.py          # User watchlist
│   ├── 4_⭐_My_Ratings.py         # User ratings
│   ├── 5_🔍_Search.py             # Search movies
│   └── 6_👤_Profile.py            # User profile
├── utils/                          # Utility modules
│   ├── database.py                 # Database operations
│   ├── auth.py                     # Authentication
│   ├── recommendations.py          # Recommendation algorithms
│   └── helpers.py                  # UI helpers
├── data/                           # Data directory
│   └── movies.db                   # SQLite database (created after setup)
├── setup.py                        # Database initialization
├── requirements.txt                # Python dependencies
├── .env                           # Environment variables
└── README.md                      # This file
```

## 🗄️ Database Schema

### Users Table
- `id` (PRIMARY KEY)
- `username` (UNIQUE)
- `email` (UNIQUE)
- `password_hash`
- `created_at`

### Movies Table
- `id` (PRIMARY KEY)
- `title`
- `genres` (comma-separated)
- `director`
- `actors` (comma-separated)
- `plot`
- `release_year`
- `rating` (average rating)
- `poster_url`
- `imdb_id`

### Ratings Table
- `id` (PRIMARY KEY)
- `user_id` (FOREIGN KEY)
- `movie_id` (FOREIGN KEY)
- `rating` (1-5)
- `timestamp`

### Watchlist Table
- `id` (PRIMARY KEY)
- `user_id` (FOREIGN KEY)
- `movie_id` (FOREIGN KEY)
- `added_at`

## 🔧 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Clone or Download
Download the project files to your local machine.

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Initialize Database
```bash
python setup.py
```

This will create the SQLite database and populate it with sample movies, TV series, and predefined users seamlessly.

### Step 4: Run the Application
```bash
streamlit run Movie_Recommendation_System.py
```

The application will open in your web browser at `http://localhost:8501`

## 👥 Sample User Accounts

After running `setup.py`, you can login with these sample accounts:

| Username | Password | Email |
|----------|----------|-------|
| john_doe | password123 | john@example.com |
| jane_smith | password123 | jane@example.com |
| movie_lover | password123 | lover@example.com |
| film_critic | password123 | critic@example.com |
| cinema_fan | password123 | fan@example.com |

## 🤖 Recommendation Algorithms

### 1. Content-Based Filtering
- Uses TF-IDF vectorization on movie features (genres, director, actors, plot)
- Calculates cosine similarity between movies
- Recommends movies similar to ones the user has rated highly

### 2. Collaborative Filtering
- **User-based**: Finds users with similar rating patterns
- **Item-based**: Finds movies with similar rating patterns
- Uses cosine similarity for user/item comparisons

### 3. Hybrid Approach
- Combines content-based (40%) and collaborative (60%) recommendations
- Handles cold start problem for new users
- Provides more diverse and accurate recommendations

## 📱 Application Pages

### 🏠 Home/Dashboard
- Personalized movie recommendations
- Top-rated movies
- User statistics
- Quick action buttons

### 🎬 Browse Movies
- Filter by genre and year
- Sort by rating, year, or title
- Pagination for large movie collections
- Detailed movie view with similar movies

### 📋 Watchlist
- View saved movies
- Remove movies from watchlist
- Quick access to movie details

### ⭐ My Ratings
- View all rated movies
- Update existing ratings
- Rating distribution charts
- Sort by various criteria

### 🔍 Search
- Search by title, actor, director, or genre
- Popular search suggestions
- Real-time search results

### 👤 Profile
- User account information
- Rating statistics and charts
- Favorite genres analysis
- Recent activity

## 🎨 UI Features

- **Glassmorphism Design**: Frosted glass pane borders overlaying a cinematic dark radial gradient
- **Dynamic Animations**: Movie cards effortlessly lift and cast neo-blue shadows on cursor hover
- **Fluid Layout**: Responsive rendering formatting perfectly to desktop and mobile workflows
- **Interactive Metric Panels**: Colorful gradient text metrics to captivate data attention
- **Star Ratings**: Interactive 5-star graphical interfaces
- **Responsive Scaling**: Streamlined tabs with deep focus visuals
- **Error Handling**: Non-obtrusive and native Streamlit error messaging

## 🔒 Security Features

- **Password Hashing**: bcrypt for secure password storage
- **Session Management**: Streamlit session state for user sessions
- **Input Validation**: Prevents SQL injection and XSS
- **Authentication Required**: Protected pages require login

## 📊 Performance Optimizations

- **Caching**: Streamlit caching for expensive operations
- **Pagination**: Efficient data loading
- **Optimized Queries**: Indexed database queries
- **Lazy Loading**: Load data only when needed

## 🚀 Future Enhancements

- **Movie Reviews**: Text reviews with sentiment analysis
- **Social Features**: Follow users, share recommendations
- **Advanced Filters**: More filtering options
- **Movie Trailers**: Embed YouTube trailers
- **Export Data**: Download ratings as CSV
- **Dark Mode**: Theme switching
- **Mobile App**: React Native or Flutter app
- **Real-time Updates**: WebSocket for live updates

## 🐛 Troubleshooting

### Common Issues

1. **Database not found**: Run `python setup.py` to create the database
2. **Import errors**: Install all requirements with `pip install -r requirements.txt`
3. **Port already in use**: Use `streamlit run app.py --server.port 8502`
4. **No recommendations**: Rate at least 3-5 movies to get personalized recommendations

### Error Messages

- **"No movies found"**: Database is empty, run setup.py
- **"Please log in"**: Authentication required, create account or login
- **"Failed to add rating"**: Database connection issue, check permissions

## 📝 Development Notes

### Adding New Movies
```python
from utils.database import Database
db = Database()
movie_id = db.add_movie(
    title="New Movie",
    genres="Action, Drama",
    director="Director Name",
    actors="Actor 1, Actor 2",
    plot="Movie plot description",
    release_year=2025,
    poster_url="https://example.com/poster.jpg"
)
```

### Custom Recommendation Logic
Modify `utils/recommendations.py` to implement custom recommendation algorithms or adjust weights in the hybrid approach.

### UI Customization
Edit `utils/helpers.py` and the `load_css()` function to customize the application's appearance.

## 📄 License

This project is created for educational purposes. Feel free to use and modify for learning and non-commercial purposes.

## 🤝 Contributing

This is a student project, but suggestions and improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For questions or issues:
- Check the troubleshooting section
- Review the code comments and docstrings
- Create an issue with detailed error information

---

**Built with ❤️ using Python and Streamlit**