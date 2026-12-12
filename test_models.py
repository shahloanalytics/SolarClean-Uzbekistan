from solarclean.soiling import simulate_soiling
from solarclean.pv_model import estimate_clean_energy
from solarclean.economics import cleaning_decision

def test_soiling_ratio_bounds():
    result = simulate_soiling(10, 0.2, [0]*10, [1]*10)
    assert all(0 <= x["soiling_ratio"] <= 1 for x in result)

def test_rain_reduces_soiling():
    dry = simulate_soiling(5, 0.3, [0]*5, [1]*5)
    wet = simulate_soiling(5, 0.3, [0, 0, 10, 0, 0], [1]*5)
    assert wet[-1]["soiling_loss_fraction"] < dry[-1]["soiling_loss_fraction"]

def test_energy_positive():
    assert estimate_clean_energy(10, 5, 40) > 0

def test_economic_output():
    result = cleaning_decision(0.1, 100, 1000, 10000)
    assert "status" in result
