from pathlib import Path

import pytest
from romper_survey import plant, truth

DATA = Path(__file__).parents[3] / "data"


@pytest.fixture
def karlawinda():
    return plant.load(DATA / "plants", "karlawinda")


def test_what_was_built_replaces_the_design_only_once_known(karlawinda):
    key = ("line-1", "milling")
    assert "SAG" in karlawinda.current("2024-01-01", known="2024-01-01")[key].value
    assert karlawinda.current("2024-01-01")[key].value == "7.5 MW ball mill"


def test_a_planned_line_adds_nothing_until_it_runs(karlawinda):
    assert plant.envelope(karlawinda, "2026Q1")[0] == pytest.approx(4000 * 90 / 365)
    assert plant.envelope(karlawinda, "2026Q4")[0] == pytest.approx(6500 * 92 / 365)
    before = plant.envelope(karlawinda, "2026Q4", known="2026-10-01")
    assert before[0] == pytest.approx(4000 * 92 / 365)


def test_no_reported_quarter_is_above_the_maximum(karlawinda):
    table = truth.load(DATA / "truth" / "quarterly.csv")
    rows = table[table.site == "karlawinda"]
    assert len(rows) > 10
    for quarter, milled in zip(rows.quarter, rows.ore_milled_kt, strict=True):
        assert milled <= plant.envelope(karlawinda, quarter)[1]


def test_bad_basis_is_refused(tmp_path):
    text = (DATA / "plants" / "karlawinda.yaml").read_text()
    (tmp_path / "x.yaml").write_text(text.replace("basis: derived", "basis: guess"))
    with pytest.raises(ValueError, match="basis"):
        plant.load(tmp_path, "x")
