"""
Step 1: Fetch EV charging stations in Malaysia from Open Charge Map,
save them to CSV, and plot them on an interactive map.

Setup:
  1. pip install requests pandas folium
  2. Get a free API key at https://openchargemap.org/site/develop/api
     (create an account -> My Profile -> My Apps)
  3. Set the key as an environment variable (do not paste it into this file,
     so it never ends up on GitHub), then run:
       export OCM_API_KEY=your_key        (Windows: set OCM_API_KEY=your_key)
       python fetch_stations.py
  4. Open stations_map.html in your browser.
"""
import os
import requests
import pandas as pd
import folium

API_KEY = os.getenv("OCM_API_KEY", "PASTE_YOUR_KEY_HERE")
URL = "https://api.openchargemap.io/v3/poi/"

params = {
    "output": "json",
    "countrycode": "MY",
    "maxresults": 5000,
    "compact": "true",
    "verbose": "false",
    "key": API_KEY,
}

resp = requests.get(URL, params=params, timeout=60)
resp.raise_for_status()
data = resp.json()
print(f"Fetched {len(data)} stations")

rows = []
for poi in data:
    addr = poi.get("AddressInfo") or {}
    conns = poi.get("Connections") or []
    powers = [c.get("PowerKW") for c in conns if c.get("PowerKW")]
    rows.append({
        "station_id": poi.get("ID"),
        "name": addr.get("Title"),
        "town": addr.get("Town"),
        "state": addr.get("StateOrProvince"),
        "lat": addr.get("Latitude"),
        "lon": addr.get("Longitude"),
        "num_connectors": len(conns),
        "max_power_kw": max(powers) if powers else None,
    })

df = pd.DataFrame(rows).dropna(subset=["lat", "lon"])
df.to_csv("stations_my.csv", index=False)
print(f"Saved {len(df)} stations with coordinates to stations_my.csv")

# Map centred on Malaysia
m = folium.Map(location=[4.2, 108.0], zoom_start=6)
for _, r in df.iterrows():
    popup = f"{r['name']}<br>{r['town'] or ''}<br>Max power: {r['max_power_kw']} kW"
    folium.CircleMarker(
        [r["lat"], r["lon"]], radius=4, popup=popup,
        color="green", fill=True, fill_opacity=0.7,
    ).add_to(m)
m.save("stations_map.html")
print("Open stations_map.html to see the map")
