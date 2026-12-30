"""Study sites and the boxes cut around them."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Site:
    key: str
    lon: float
    lat: float
    ticker: str | None = None

    def bbox(self, half_deg: float) -> tuple[float, float, float, float]:
        """West, south, east, north."""
        return (self.lon - half_deg, self.lat - half_deg, self.lon + half_deg, self.lat + half_deg)


# Coordinates: Geoscience Australia, Australian Operating Mines.
SITES = {
    s.key: s
    for s in (
        Site("karlawinda", 120.0997, -23.7646, "CMM"),
        Site("pilgangoora", 118.8953, -21.0723, "PLS"),
        Site("gruyere", 123.8452, -27.9844),
        Site("bellevue", 120.5577, -27.6389, "BGL"),
        Site("kathleen_valley", 120.5581, -27.4694, "LTR"),
    )
}
