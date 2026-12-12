def estimate_clean_energy(capacity_kwp, irradiation_kwh_m2_day,
                          module_temperature_c, azimuth_deg=180,
                          system_derate=0.82, temp_coefficient=-0.0035):
    """
    Simplified clean-reference daily yield estimate.
    This is a screening model, not a bankable PV simulation.
    """
    if capacity_kwp <= 0 or irradiation_kwh_m2_day < 0:
        raise ValueError("Capacity must be positive and irradiation non-negative")
    temp_factor = max(0.5, 1.0 + temp_coefficient * (module_temperature_c - 25.0))
    # Orientation penalty is a coarse placeholder; replace with transposition model.
    azimuth_deviation = abs(((azimuth_deg - 180 + 180) % 360) - 180)
    orientation_factor = max(0.75, 1.0 - (azimuth_deviation / 180.0) * 0.18)
    return capacity_kwp * irradiation_kwh_m2_day * system_derate * temp_factor * orientation_factor
