def cleaning_decision(soiling_loss_fraction, clean_energy_kwh_day, tariff_uzs,
                      cleaning_cost_uzs, forecast_rain_mm=0.0,
                      forecast_rain_effectiveness=0.35, horizon_days=7):
    loss = max(0.0, min(0.8, soiling_loss_fraction))
    daily_lost_kwh = clean_energy_kwh_day * loss
    daily_value = daily_lost_kwh * tariff_uzs
    # Expected recovery is reduced by forecast rainfall's potential natural cleaning.
    rain_cleaning_fraction = forecast_rain_effectiveness * (1.0 - pow(2.718281828, -max(0, forecast_rain_mm)/2.0))
    recoverable_fraction = loss * (1.0 - rain_cleaning_fraction)
    recoverable_daily_value = clean_energy_kwh_day * recoverable_fraction * tariff_uzs
    benefit = recoverable_daily_value * horizon_days - cleaning_cost_uzs
    payback = (cleaning_cost_uzs / recoverable_daily_value) if recoverable_daily_value > 0 else float("inf")

    if forecast_rain_mm >= 3 and rain_cleaning_fraction >= 0.2:
        status, message = "WAIT_RAIN", "Yaqin kunlarda yog‘ingarchilik kutilmoqda. Yomg‘irdan keyin changlanishni qayta baholang."
    elif benefit > 0:
        status, message = "CLEAN_NOW", "Tanlangan prognoz davrida tozalash iqtisodiy jihatdan foydali ko‘rinadi."
    else:
        status, message = "MONITOR", "Hozircha tozalash xarajati prognoz qilinayotgan energiya qiymati bilan qoplanmaydi. Monitoringni davom ettiring."

    return {
        "status": status,
        "message": message,
        "daily_loss_kwh": daily_lost_kwh,
        "daily_loss_value_uzs": daily_value,
        "expected_net_benefit_uzs": benefit,
        "payback_days": payback,
        "payback_days_label": f"{payback:.1f} kun" if payback != float("inf") else "Hisoblab bo‘lmaydi"
    }
