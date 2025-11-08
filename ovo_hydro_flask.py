from flask import Flask, render_template_string
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
URL = "https://www.ovohydro.com/events"

def fetch_events():
    resp = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    events = []
    # Try to find all event tiles (Hydro uses a <div> or <article> for each event)
    for item in soup.select("article, .event, .event-listing, .event-item"):
        title = item.select_one("h3, .event-title, .title")
        date = item.select_one("time, .event-date, .date")
        if title:
            events.append({
                "artist": title.get_text(strip=True),
                "date": date.get_text(strip=True) if date else "Date not listed"
            })
    return events

@app.route("/")
def home():
    events = fetch_events()
    html = """
    <html>
    <head>
        <title>OVO Hydro Events</title>
        <style>
            body { font-family: Arial; background: #111; color: white; text-align: center; }
            h1 { color: #00bfff; }
            .event { margin: 10px auto; padding: 10px; background: #222; border-radius: 10px; width: 60%; }
        </style>
    </head>
    <body>
        <h1>🎤 OVO Hydro Upcoming Events</h1>
        {% if events %}
            {% for e in events %}
                <div class="event">
                    <strong>{{ e.artist }}</strong><br>{{ e.date }}
                </div>
            {% endfor %}
        {% else %}
            <p>No events found — the website layout might have changed.</p>
        {% endif %}
    </body>
    </html>
    """
    return render_template_string(html, events=events)

if __name__ == "__main__":
    app.run(debug=True)
