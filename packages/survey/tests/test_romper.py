import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from romper_survey import activity, cli, error_budget, icesat2, mines, sentinel2, truth
from romper_survey.sites import SITES

DATA = Path(__file__).parents[3] / "data"


def item(date: str, cloud: float, baseline: str = "05.00") -> dict:
    return {
        "id": f"S2A_MSIL2A_{date}_R017_T50KRU_x",
        "properties": {
            "datetime": f"{date}T00:00:00Z",
            "eo:cloud_cover": cloud,
            "s2:processing_baseline": baseline,
        },
    }


@pytest.mark.parametrize(
    ("date", "want"), [("2024-01-01", "2024Q1"), ("2024-03-31", "2024Q1"), ("2024-12-31", "2024Q4")]
)
def test_quarter(date, want):
    assert sentinel2.quarter(date) == want


def test_tile():
    assert sentinel2.tile(item("2024-01-01", 0)["id"]) == "50KRU"
    with pytest.raises(ValueError, match="no MGRS tile"):
        sentinel2.tile("bad")


def test_pick_prefers_clear_scenes_and_new_processing():
    items = [
        item("2024-01-05", 9),
        item("2024-01-09", 1, "05.00"),
        item("2024-01-09", 2, "05.10"),
        item("2024-02-01", 20),
        item("2024-04-01", 5),
    ]
    got = sentinel2.pick(items, 2)
    assert [(q, d) for q, d, _ in got] == [
        ("2024Q1", "2024-01-09"),
        ("2024Q1", "2024-01-05"),
        ("2024Q2", "2024-04-01"),
    ]
    assert got[0][2]["properties"]["s2:processing_baseline"] == "05.10"


def test_error_budget_published_figures():
    args = {"area_km2": 1.0, "density_t_m3": 1.5}
    assert error_budget.rise_m(1.1, **args) == pytest.approx(0.733, abs=1e-3)
    assert error_budget.tonnage_error(0.3, 1.1, **args) == pytest.approx(0.409, abs=1e-3)
    assert error_budget.tonnage_error(0.3, 4.4, **args) == pytest.approx(0.102, abs=1e-3)
    assert error_budget.max_bias_m(0.05, 1.1, **args) == pytest.approx(0.037, abs=1e-3)
    with pytest.raises(ValueError, match="positive"):
        error_budget.rise_m(1.1, 0, 1.5)


PUBLISHED_BASELINE = {
    "bellevue": 0.085,
    "gruyere": 0.065,
    "karlawinda": 0.050,
    "kathleen_valley": 0.153,
    "pilgangoora": 0.136,
}


def test_baseline_published_figures():
    df = truth.load(DATA / "truth" / "quarterly.csv")
    got = {s: truth.persistence_mape(g.ore_milled_kt) for s, g in df.groupby("site")}
    assert got == pytest.approx(PUBLISHED_BASELINE, abs=6e-4)
    assert df.source.str.startswith("https://").all()


def test_truth_rejects_duplicates(tmp_path):
    f = tmp_path / "t.csv"
    f.write_text("site,quarter,ore_milled_kt\na,2024Q1,1\na,2024Q1,2\n")
    with pytest.raises(ValueError, match="duplicate"):
        truth.load(f)


def test_reference_mines():
    n = {
        s: len(json.loads((DATA / "reference" / f"{s}_mines.geojson").read_text())["features"])
        for s in mines.LAYERS
    }
    assert n == {"operating": 347, "developing": 55, "care_maintenance": 136}


def test_mines_rejects_truncated_response(monkeypatch):
    class Response:
        def raise_for_status(self): ...
        def json(self):
            return {"features": [1], "exceededTransferLimit": True}

    monkeypatch.setattr(mines.requests, "get", lambda *a, **k: Response())
    with pytest.raises(RuntimeError, match="incomplete"):
        mines.fetch("operating")


def test_icesat2_clips_near_miss(monkeypatch):
    site = SITES["pilgangoora"]
    # Easternmost beam on 2024-04-24 passed just west of the site box.
    series = [{"beam": "gt3r", "lat_lon_elev": [[-21.07, 118.845, 160.0], [-21.07, 118.9, None]]}]
    replies = {"getTracks": {"output": {"track": [559]}}, "atl06": {"series": series}}
    monkeypatch.setattr(icesat2, "_get", lambda endpoint, params: replies[endpoint])
    assert icesat2.heights(site, "2024-04-24").empty
    inside = icesat2.parse(
        {"series": [{"beam": "x", "lat_lon_elev": [[-21.07, 118.9, 1.0]]}]}, "d", 1
    )
    assert len(icesat2.clip(pd.DataFrame(inside), site.bbox(0.045))) == 1


def test_cli_baseline(capsys):
    assert cli.main(["--data", str(DATA), "baseline"]) == 0
    assert "karlawinda: 15 quarters, persistence error 5.0%" in capsys.readouterr().out


def test_nanmedian_matches_numpy():
    a = np.random.default_rng(1).random((4, 30, 30), dtype="f4")
    a[a < 0.3] = np.nan
    a[:, 0, 0] = np.nan
    with np.errstate(all="ignore"), pytest.warns(RuntimeWarning):
        want = np.nanmedian(a, axis=0)
    np.testing.assert_allclose(activity.nanmedian(a), want, rtol=1e-6)


def test_change_ignores_scene_wide_shift():
    cube = np.full((3, 4, 40, 40), 0.2, dtype="f4")
    cube[1] += 0.2  # haze over everything
    cube[2, :, 10:20, 10:20] += 0.3
    change = activity.changed(cube)
    assert not change[0].any()
    assert change[1].sum() == 100


def test_backtest_finds_a_planted_signal():
    q = [f"202{y}Q{n}" for y in (3, 4) for n in (1, 2, 3, 4)]
    v = np.arange(8.0)
    truth_df = pd.DataFrame({"quarter": q, "ore_milled_kt": v, "total_moved": v[::-1]})
    sig = pd.DataFrame({"quarter": q, "changed_km2": v, "wet_km2": v % 3})
    got = activity.backtest(sig, truth_df).set_index(["signal", "target"])
    assert got.loc[("changed_km2", "ore_milled_kt"), "rho"] == pytest.approx(1)
    assert got.loc[("changed_km2", "total_moved"), "rho"] == pytest.approx(-1)
    assert got.loc[("changed_km2", "ore_milled_kt"), "p"] < 0.01


def planted(site: str, sign: float) -> pd.DataFrame:
    q = [str(p) for p in pd.period_range("2023Q1", periods=12, freq="Q")]
    v = np.random.default_rng(3).permutation(12).astype(float)
    return pd.DataFrame({"site": site, "quarter": q, "s": sign * v, "ore_milled_kt": 100 + v})


def test_pooled_finds_shared_signal_and_cancels_opposites():
    rho, p = activity.pooled(pd.concat([planted("a", 1), planted("b", 1)]), "s", 500)
    assert rho == pytest.approx(1)
    assert p < 0.01
    rho, p = activity.pooled(pd.concat([planted("a", 1), planted("b", -1)]), "s", 500)
    assert rho == pytest.approx(0, abs=1e-9)
    assert p > 0.5


def test_forecast_uses_only_earlier_quarters():
    df = planted("a", 1)
    got = activity.forecast_errors(df, "s")
    assert len(got) == 6
    assert got.model.max() < 1e-9
    df.loc[11, "ore_milled_kt"] = 500.0
    changed = activity.forecast_errors(df, "s")
    pd.testing.assert_frame_equal(got.iloc[:-1], changed.iloc[:-1])


def write_chips(folder: Path, frames: dict[str, np.ndarray]) -> None:
    bounds = (700000.0, 7360000.0, 710000.0, 7370000.0)
    for name, refl in frames.items():
        bands = (refl * 1e4 + 1000).astype("u2")
        scl = np.full((1, *refl.shape[1:]), 5, dtype="u2")
        np.savez(
            folder / f"{name}.npz",
            a=np.concatenate([bands, scl]),
            bounds=bounds,
            crs="EPSG:32750",
            offset=1000,
        )


def test_dam_signal_subtracts_control(tmp_path):
    base = np.full((4, 500, 500), 0.2)
    rained = base.copy()
    rained[:, :, ::4] += 0.1  # a quarter of all ground greens up
    worked = base.copy()
    worked[:, 200:300, 200:300] += 0.1  # only the dam changes
    write_chips(
        tmp_path,
        {
            "2024Q1_2024-02-01": base,
            "2024Q2_2024-05-01": rained,
            "2024Q3_2024-08-01": base,
            "2025Q1_2025-02-01": base,
            "2025Q2_2025-05-01": worked,
        },
    )
    ring = [(704000, 7364000), (706000, 7364000), (706000, 7366000), (704000, 7366000)]
    utm = {"type": "Polygon", "coordinates": [[*ring, ring[0]]]}
    geometry = activity.transform_geom("EPSG:32750", "EPSG:4326", utm)
    got = activity.dam_signals(tmp_path, geometry).set_index("quarter")
    assert list(got.index) == ["2024Q2", "2024Q3", "2025Q2"]  # 2025Q1 follows a gap
    assert got.changed["2024Q2"] == pytest.approx(0, abs=0.02)
    assert got.changed["2025Q2"] == pytest.approx(1, abs=0.05)


def test_event_list_is_big_enough_and_split_by_mine():
    table = truth.events(Path(__file__).parents[3] / "data" / "truth" / "events.csv")
    assert (table.days_unsure <= 31).sum() >= 15
    for _, half in table.groupby("split"):
        assert set(half.event) == {"start", "stop"}
        assert half.site.nunique() >= 8
