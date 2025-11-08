import requests
from bs4 import BeautifulSoup
import time
import json
import os

# CONFIGURATION
URL = "https://www.ovohydro.com/events"
CHECK_INTERVAL_SECONDS = 60 * 30  # e.g., check every 30 minutes
DATA_FILE = "ovo_hydro_events.json"

def fetch_events():
    """Fetch the current list of events (artist/act names + date) from the site."""
    resp = requests.get(URL)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    events = []
    # Note: The actual HTML structure may differ — you’ll need to inspect the page
    for item in soup.select(".event-listing .event-item"):
        # Example: each event-item might contain <h3 class="event-title">Artist Name</h3> and <time class="event-date">Date info</time>
        title_el = item.select_one(".event-title")
        date_el = item.select_one(".event-date")
        if title_el and date_el:
            artist = title_el.get_text(strip=True)
            date = date_el.get_text(strip=True)
            events.append({"artist": artist, "date": date})
    return events

def load_old_events():
    if os.path.isfile(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_events(events):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(events, f, ensure_ascii=False, indent=2)

def find_new_events(old_events, new_events):
    old_set = {(e["artist"], e["date"]) for e in old_events}
    new_set = {(e["artist"], e["date"]) for e in new_events}
    added = new_set - old_set
    return [e for e in new_events if (e["artist"], e["date"]) in added]

def alert(new_entries):
    for e in new_entries:
        print(f"➡️ New event added: {e['artist']} on {e['date']}")

def main():
    print("Starting event monitor for OVO Hydro ...")
    old_events = load_old_events()

    while True:
        try:
            new_events = fetch_events()
            added = find_new_events(old_events, new_events)
            if added:
                alert(added)
                # You might also do email/Slack/Discord notifications here
                old_events = new_events
                save_events(new_events)
            else:
                print("No new events found. Checked at", time.strftime("%Y-%m-d %H:%M:%S"))
        except Exception as exc:
            print("Error while fetching or processing:", exc)

        time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    main()
