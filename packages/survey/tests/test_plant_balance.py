from pathlib import Path

import pytest
from romper_survey import plant

PLANTS = Path("data/plants")


def test_gold_follows_ore_grade_and_recovery() -> None:
    values = {
        "oxide_share": 0.0,
        "hard_capacity": 3.65,
        "soft_capacity": 5.0,
        "running": 1.0,
        "line2_capacity": 1.0,
        "line2_running": 1.0,
        "grade": 3.11035,
        "recovery": 0.5,
        "dry_density": 1.0,
        "beach_area": 1.0,
    }
    result = plant.balance(values, days=100, line2_days=0)
    assert result["ore_kt"] == pytest.approx(1000)
    assert result["gold_koz"] == pytest.approx(50)
    assert result["rise_m"] == pytest.approx(1)


def test_every_result_has_an_ordered_range_and_repeats() -> None:
    model = plant.load(PLANTS, "karlawinda")
    first = plant.simulate(model, 92, 92)
    assert first == plant.simulate(model, 92, 92)
    assert all(low < middle < high for low, middle, high in first.values())


def test_a_swing_is_zero_when_the_input_does_not_matter() -> None:
    moved = plant.swings(plant.load(PLANTS, "karlawinda"), 92, 0)
    assert moved["line2_running"]["ore_kt"] == 0
    assert moved["dry_density"]["gold_koz"] == 0
    assert moved["dry_density"]["rise_m"] < 0
