import os
import json
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv("keys.env")
API_KEY = os.getenv("API_KEY")

session = requests.Session()

# ------------------- STATE & RAW CSV -------------------
STATE_FILE = "state_series.json"
RAW_CSV = r"C:\Users\baida\OneDrive\Desktop\AI_recomendation\data\raw\series\series_raw.csv"

# ------------------- State helpers -------------------
def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {"last_page": 0}

def save_state(last_page):
    with open(STATE_FILE, "w") as f:
        json.dump({"last_page": last_page}, f)

# ------------------- Safe request -------------------
def safe_request(url, retries=3):
    for _ in range(retries):
        r = session.get(url)
        if r.status_code == 200:
            return r.json()
        time.sleep(1)
    return None

# ------------------- Get series details -------------------
def get_series_details(series_id):
    url = f"https://api.themoviedb.org/3/tv/{series_id}?api_key={API_KEY}&language=en-US"
    details = safe_request(url)
    if not details:
        return None

    ext_url = f"https://api.themoviedb.org/3/tv/{series_id}/external_ids?api_key={API_KEY}"
    external = safe_request(ext_url)
    imdb_id = external.get("imdb_id") if external else None

    genres = [g["name"] for g in details.get("genres", [])]

    return {
        "series_id": series_id,
        "series_name": details.get("name"),
        "overview": details.get("overview"),
        "first_air_date": details.get("first_air_date"),
        "genres": ", ".join(genres),
        "popularity": details.get("popularity"),
        "vote_average": details.get("vote_average"),
        "imdb_id": imdb_id
    }

# ------------------- Extract series -------------------
def extract_series():
    state = load_state()
    last_page = state["last_page"]

    # Full first run 100 pages and incremental 20 pages after
    if last_page == 0:
        new_pages = 100
        print("FIRST RUN → FULL EXTRACT (100 pages)")
    else:
        new_pages = 20
        print("INCREMENTAL RUN → 20 new pages")

    start_page = last_page + 1
    end_page = start_page + new_pages - 1

    all_series = []

    for page in range(start_page, end_page + 1):
        url = f"https://api.themoviedb.org/3/tv/popular?api_key={API_KEY}&language=en-US&page={page}"
        response = safe_request(url)
        if not response:
            print(f"Skipping page {page}")
            continue

        for s in response.get("results", []):
            details = get_series_details(s["id"])
            if details:
                all_series.append(details)

        # Protect TMDB API
        time.sleep(0.25)

        save_state(page)

    # ------------------- Merge with existing CSV -------------------
    new_df = pd.DataFrame(all_series)

    if os.path.exists(RAW_CSV):
        old_df = pd.read_csv(RAW_CSV)
        merged_df = pd.concat([old_df, new_df], ignore_index=True)
        merged_df.drop_duplicates(subset="imdb_id", inplace=True)
    else:
        merged_df = new_df

    merged_df.to_csv(RAW_CSV, index=False, encoding="utf-8")
    print(f"CSV updated → {RAW_CSV}")
    print(f"Total series in CSV: {len(merged_df)}")

    return merged_df

# ------------------- RUN -------------------
if __name__ == "__main__":
    df = extract_series()
