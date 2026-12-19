import pytest

from kurort_ai.monitoring.drift import psi, verdict


def test_psi_stable_and_drift():
    base = [i / 100 for i in range(200)]
    assert psi(base, base) < 0.01
    assert psi(base, [v + 5 for v in base]) > 0.2
    assert verdict(0.05) == "stable" and verdict(0.15) == "warning" and verdict(0.5) == "drift"
    with pytest.raises(ValueError):
        psi([], [1])
