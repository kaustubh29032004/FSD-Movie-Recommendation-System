"""
Fetch real movie poster URLs from Wikipedia (no API key needed).
Usage: python fetch_posters.py
"""
import requests
import sqlite3
import time

DB_PATH = "data/movies.db"
WIKI_API = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "MovieRecommendationSystem/1.0 (educational project)"}


def fetch_poster_from_wikipedia(title: str, year: int) -> str:
    """Search Wikipedia for the movie and return its main image URL."""
    search_query = f"{title} {year} film"
    try:
        # Step 1: Search for the page
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": search_query,
            "srlimit": 1,
            "format": "json"
        }
        res = requests.get(WIKI_API, params=search_params, headers=HEADERS, timeout=8)
        results = res.json().get("query", {}).get("search", [])
        if not results:
            return ""

        page_title = results[0]["title"]

        # Step 2: Get the page's main image
        image_params = {
            "action": "query",
            "titles": page_title,
            "prop": "pageimages",
            "pithumbsize": 500,
            "format": "json"
        }
        res = requests.get(WIKI_API, params=image_params, headers=HEADERS, timeout=8)
        pages = res.json().get("query", {}).get("pages", {})
        for page in pages.values():
            thumb = page.get("thumbnail", {})
            if thumb.get("source"):
                return thumb["source"]
    except Exception as e:
        print(f"  Error fetching '{title}': {e}")
    return ""


def update_posters():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, release_year FROM movies")
    movies = cursor.fetchall()

    print(f"Fetching posters for {len(movies)} movies via Wikipedia...\n")
    updated = 0

    for movie_id, title, year in movies:
        poster_url = fetch_poster_from_wikipedia(title, year)

        if poster_url:
            cursor.execute("UPDATE movies SET poster_url = ? WHERE id = ?", (poster_url, movie_id))
            conn.commit()
            print(f"  ✅ {title} ({year})")
            updated += 1
        else:
            print(f"  ❌ {title} ({year}) — not found")

        time.sleep(0.5)  # be polite to Wikipedia's servers

    conn.close()
    print(f"\nDone! Updated {updated}/{len(movies)} posters.")


if __name__ == "__main__":
    update_posters()
