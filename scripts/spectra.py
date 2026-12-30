"""Can Sentinel-2 colour tell tailings from other disturbed ground at a mine it has not seen?

Rule, fixed before any result was read:

- One clear image per mine, ten bands at 20 m. Labels are the outlines in the site plans.
- Classes: tailings, and earthworks (pit, dump and works). Water pixels are left out.
- Inputs are band ratios, so brightness and slope matter less.
- A linear classifier is trained on four mines and tested on the fifth, for each mine in turn.
- Pass: mean balanced accuracy of at least 75%, and at least 65% at every mine. Chance is 50%.

    uv run python scripts/spectra.py
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
import requests
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_bounds as grid
from rasterio.warp import transform_geom
from rasterio.windows import from_bounds
from romper_survey import plan, sentinel2
from romper_survey.activity import CLEAR, WGS84
from romper_survey.plan import Label
from romper_survey.sites import SITES

BANDS = ("B02", "B03", "B04", "B05", "B06", "B07", "B8A", "B11", "B12", "SCL")
MINES = ("bellevue", "gruyere", "karlawinda", "kathleen_valley", "pilgangoora")
WORKS = (Label.PIT, Label.DUMP, Label.WORKS)
PER_CLASS = 2000
PASS_MEAN, PASS_EACH = 0.75, 0.65


def load(mine: str, token: str) -> tuple[str, np.ndarray, np.ndarray, str]:
    chip = sorted(Path(f"data/s2/{mine}").glob("2*.npz"))[-1]
    day = chip.stem.split("_")[1]
    with np.load(chip) as z:
        box, crs = tuple(float(v) for v in z["bounds"]), str(z["crs"])
    items = [
        i
        for i in sentinel2.search(SITES[mine], f"{day}T00:00:00Z", f"{day}T23:59:59Z")
        if i["assets"]
    ]
    epsg = crs.split(":")[-1]
    item = next(i for i in items if sentinel2.tile(i["id"])[:2] == epsg[-2:])

    def band(name: str) -> np.ndarray:
        how = Resampling.nearest if name == "SCL" else Resampling.average
        with rasterio.open(f"{item['assets'][name]['href']}?{token}") as f:
            window = from_bounds(*box, f.transform)
            return f.read(1, window=window, out_shape=(500, 500), resampling=how, boundless=True)

    with ThreadPoolExecutor(5) as pool:
        raw = list(pool.map(band, BANDS))
    bands = np.stack([(b.astype(float) - 1000) / 1e4 for b in raw[:-1]])
    ok = np.isin(raw[-1], CLEAR) & (np.stack(raw[:-1]) > 0).all(0) & (bands > 0.001).all(0)
    ok &= bands[1] < bands[7]  # not open water
    label = np.zeros((500, 500), dtype=int)
    for s in plan.load(Path("data"), mine).current().values():
        odds = s.odds()
        best = max(odds, key=lambda k: odds[k])
        kind = 1 if best == Label.TAILINGS else 2 if best in WORKS else 0
        if kind:
            shape = transform_geom(WGS84, crs, s.geometry)
            label[rasterize([shape], out_shape=(500, 500), transform=grid(*box, 500, 500)) > 0] = (
                kind
            )
    keep = ok & (label > 0)
    logs = np.log(bands[:, keep])
    return mine, (logs - logs.mean(0)).T[:, :-1], label[keep], day


def fit(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    a, b = x[y == 1], x[y == 2]
    pooled = (np.cov(a.T) + np.cov(b.T)) / 2 + 1e-4 * np.eye(x.shape[1])
    w = np.linalg.solve(pooled, a.mean(0) - b.mean(0))
    return w, float(w @ (a.mean(0) + b.mean(0)) / 2)


def balanced(x: np.ndarray, y: np.ndarray, w: np.ndarray, cut: float) -> tuple[float, float]:
    said = x @ w > cut
    return float(said[y == 1].mean()), float((~said[y == 2]).mean())


def main() -> None:
    token = requests.get(sentinel2.TOKEN, timeout=30).json()["token"]
    with ThreadPoolExecutor(3) as pool:
        data = {m: (x, y, d) for m, x, y, d in pool.map(lambda m: load(m, token), MINES)}
    rng = np.random.default_rng(0)

    def sample(m: str) -> tuple[np.ndarray, np.ndarray]:
        x, y, _ = data[m]
        pick = np.concatenate([rng.choice(np.flatnonzero(y == k), PER_CLASS) for k in (1, 2)])
        return x[pick], y[pick]

    train = {m: sample(m) for m in MINES}
    scores = {}
    for m in MINES:
        x = np.vstack([train[k][0] for k in MINES if k != m])
        y = np.concatenate([train[k][1] for k in MINES if k != m])
        tail, earth = balanced(data[m][0], data[m][1], *fit(x, y))
        own = np.mean(balanced(data[m][0], data[m][1], *fit(*train[m])))
        scores[m] = (tail + earth) / 2
        print(
            f"{m:16}{data[m][2]}  tailings {tail:.0%}  earthworks {earth:.0%}  "
            f"unseen {scores[m]:.0%}  trained on itself {own:.0%}"
        )
    mean = float(np.mean(list(scores.values())))
    ok = mean >= PASS_MEAN and min(scores.values()) >= PASS_EACH
    print(json.dumps({"mean": round(mean, 3), "passed": ok}))


if __name__ == "__main__":
    main()
