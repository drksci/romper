"""How height error on a tailings dam turns into tonnage error."""


def rise_m(tonnes_mt: float, area_km2: float, density_t_m3: float) -> float:
    """Average rise in metres from depositing tonnes_mt over the dam."""
    if min(tonnes_mt, area_km2, density_t_m3) <= 0:
        raise ValueError("inputs must be positive")
    return tonnes_mt / (density_t_m3 * area_km2)


def tonnage_error(bias_m: float, tonnes_mt: float, area_km2: float, density_t_m3: float) -> float:
    """Fractional tonnage error from a height bias shared by the whole dam."""
    return bias_m / rise_m(tonnes_mt, area_km2, density_t_m3)


def max_bias_m(target: float, tonnes_mt: float, area_km2: float, density_t_m3: float) -> float:
    """Largest height bias that keeps tonnage error within target."""
    return target * rise_m(tonnes_mt, area_km2, density_t_m3)
