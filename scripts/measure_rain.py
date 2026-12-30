"""Daily rain at every panel mine, from the ERA5 weather record. The control for wetness."""

from pathlib import Path

import pandas as pd
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"

parts = []
for p in pd.read_csv("data/truth/panel.csv").itertuples():
    query = {"latitude": p.lat, "longitude": p.lon, "start_date": p.start, "end_date": p.end}
    r = requests.get(URL, params=query | {"daily": "precipitation_sum"}, timeout=60)
    r.raise_for_status()
    day = r.json()["daily"]
    parts.append(
        pd.DataFrame({"site": p.site, "date": day["time"], "value": day["precipitation_sum"]})
    )
pd.concat(parts).to_csv(Path("data/measurements/rain.csv"), index=False)
