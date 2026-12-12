import numpy as np

def simulate_soiling(days, deposition_pct_per_day, rainfall_mm, wind_ms,
                     rain_effectiveness=0.35, initial_loss_pct=0.0, tilt_deg=25):
    """
    Simplified, transparent daily soiling model.
    Inputs are scenario parameters, not direct dust measurements.
    Output soiling_ratio is the fraction of clean-panel performance retained.
    """
    if days < 1:
        raise ValueError("days must be >= 1")
    rain = np.asarray(rainfall_mm, dtype=float)
    wind = np.asarray(wind_ms, dtype=float)
    if len(rain) != days or len(wind) != days:
        raise ValueError("rainfall_mm and wind_ms must have length=days")
    if np.any(rain < 0) or np.any(wind < 0):
        raise ValueError("Rainfall and wind cannot be negative")

    loss = np.zeros(days)
    loss[0] = np.clip(initial_loss_pct / 100.0, 0, 0.8)
    # Tilt modifier: flatter panels generally retain more deposited material.
    tilt_factor = float(np.clip(1.25 - tilt_deg / 100.0, 0.45, 1.25))
    for i in range(days):
        if i > 0:
            # Daily deposition is bounded to prevent unrealistic accumulation.
            added = (deposition_pct_per_day / 100.0) * tilt_factor
            # Wind term is deliberately weak and bounded; it is not a dust sensor.
            wind_removal = min(0.0015, max(0.0, wind[i] - 5.0) * 0.00008)
            loss[i] = np.clip(loss[i-1] + added - wind_removal, 0, 0.65)
        # Rain removal is partial and depends on rainfall amount.
        rain_factor = 1.0 - np.exp(-rain[i] / 2.0)
        removal = loss[i] * rain_effectiveness * rain_factor
        loss[i] = max(0.0, loss[i] - removal)
    return [{"day": i + 1, "soiling_loss_fraction": float(loss[i]),
             "soiling_ratio": float(1.0 - loss[i])} for i in range(days)]
