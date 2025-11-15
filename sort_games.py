import requests
import os
import csv
from howlongtobeatpy import HowLongToBeat
from dotenv import load_dotenv

# Load environment variables 
load_dotenv()
STEAM_API_KEY = os.getenv("STEAM_API_KEY")
STEAM_USER_ID = os.getenv("STEAM_USER_ID")

# Get Steam library 
def get_steam_library(api_key, user_id):
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
    params = {
        "key": api_key,
        "steamid": user_id,
        "include_appinfo": True,
        "include_played_free_games": True
    }
    response = requests.get(url, params=params)
    data = response.json()
    games = data["response"]["games"]
    return [game["name"] for game in games]

# Query HowLongToBeat 
def get_hltb_time(game_name):
    hltb = HowLongToBeat()
    results = hltb.search(game_name)
    if results:
        best_match = max(results, key=lambda x: x.similarity)
        if best_match.main_story and best_match.main_story > 0:
            return best_match.main_story, best_match.game_name
    return None, None

#  Compare library with HLTB and save to CSV
def compare_library_with_hltb(api_key, user_id, output_file="steam_hltb.csv"):
    library = get_steam_library(api_key, user_id)
    skip_list = {"Counter-Strike", "Dota", "CS:GO", "PUBG", "Overwatch", "Rainbow Six Siege"}
    results = []

    total = len(library)
    print(f"Found {total} games in your Steam library.")
    print("Looking up HowLongToBeat times...")

    for idx, game in enumerate(library, start=1):
        if any(skip.lower() in game.lower() for skip in skip_list):
            print(f"[{idx}/{total}] Skipping multiplayer-only: {game}")
            continue

        print(f"[{idx}/{total}] Searching HLTB for: {game}")
        hltb_time, matched_name = get_hltb_time(game)
        if hltb_time:
            print(f"   → Found match: {matched_name}, ~{hltb_time} hours")
            results.append((game, matched_name, hltb_time))
        else:
            print(f"   → No single-player data found")

    # Sort by shortest main story time
    results.sort(key=lambda x: x[2])

    # Save to CSV
    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Steam Game", "HLTB Match", "Main Story Hours"])
        writer.writerows(results)

    print(f"\n✅ Done! Results saved to {output_file}")

# RUN 
compare_library_with_hltb(STEAM_API_KEY, STEAM_USER_ID)
