import requests
import pandas as pd
import os
from datetime import datetime
import time

os.makedirs("data", exist_ok=True)

csv_file = os.path.join("data", "imdb_top250_live.csv")
excel_file = os.path.join("data", "imdb_top250_live.xlsx")

def get_imdb_data():
    url = "https://raw.githubusercontent.com/erik-sytnyk/movies-list/master/db.json"

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()

        data = response.json()
        movies = data.get("movies", [])

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        imdb_data = []

        for i, movie in enumerate(movies[:250], start=1):
            imdb_data.append({
                'Timestamp': timestamp,
                'Rank': i,
                'Movie Title': movie.get('title', ''),
                'Year': movie.get('year', ''),
                'IMDb Rating': movie.get('rating', 'N/A')
            })

        return imdb_data

    except Exception as e:
        print(f"⚠️ Error fetching data: {e}")
        return None

def save_data(imdb_data):
    df_new = pd.DataFrame(imdb_data)

    if os.path.exists(csv_file):
        df_new.to_csv(csv_file, mode='a', index=False, header=False)
    else:
        df_new.to_csv(csv_file, index=False)

    try:
        if os.path.exists(excel_file):
            df_existing = pd.read_excel(excel_file)
            df_combined = pd.concat([df_existing, df_new], ignore_index=True)
            df_combined.to_excel(excel_file, index=False)
        else:
            df_new.to_excel(excel_file, index=False)

    except PermissionError:
        print("⚠️ Close the Excel file to allow updates.")

def display_data(imdb_data):
    print("\n====================================================")
    print(f" IMDb Top 250 Movies at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("====================================================")
    print(f"{'Rank':<6} {'Movie Title':<40} {'Year':<10} {'Rating':<10}")
    print("-" * 70)

    for movie in imdb_data[:10]:
        print(f"{movie['Rank']:<6} {movie['Movie Title']:<40} "
              f"{movie['Year']:<10} {movie['IMDb Rating']:<10}")

def main():
    print("🎬 Starting Live IMDb Top 250 Scraper...")
    print("Press Ctrl + C to stop.\n")

    try:
        while True:
            imdb_data = get_imdb_data()

            if imdb_data:
                os.system("cls" if os.name == "nt" else "clear")
                display_data(imdb_data)
                save_data(imdb_data)
            else:
                print("⚠️ Skipping this update due to network issue.")

            time.sleep(60)   

    except KeyboardInterrupt:
        print("\n🛑 Scraper stopped by user.")
        print(f"✅ Data saved in: {csv_file} and {excel_file}")

if __name__ == "__main__":
    main()

