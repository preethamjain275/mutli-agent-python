import numpy as np
from datetime import datetime

# Normal operating ranges
NORMAL_RANGES = {
    "temperature": (60.0, 80.0),   # Celsius
    "vibration":   (0.10, 0.50),   # mm/s
    "pressure":    (90.0, 110.0),  # PSI
    "rpm":         (1400, 1600),   # RPM
    "current":     (8.0,  12.0),   # Amps
}

# Failure state ranges
FAILURE_RANGES = {
    "temperature": (90.0, 115.0),
    "vibration":   (0.80, 1.60),
    "pressure":    (65.0, 85.0),
    "rpm":         (1700, 1950),
    "current":     (15.0, 22.0),
}


def generate_sensor_reading(failure_mode=False, failure_intensity=0.5):
    """
    Generate one sensor snapshot.
    failure_intensity: 0.0 = near-normal, 1.0 = full failure
    """
    data = {}
    for key in NORMAL_RANGES:
        n_lo, n_hi = NORMAL_RANGES[key]
        f_lo, f_hi = FAILURE_RANGES[key]

        if failure_mode:
            lo = n_lo + (f_lo - n_lo) * failure_intensity
            hi = n_hi + (f_hi - n_hi) * failure_intensity
        else:
            lo, hi = n_lo, n_hi

        # Add small gaussian noise for realism
        base = np.random.uniform(lo, hi)
        noise = np.random.normal(0, (hi - lo) * 0.03)
        data[key] = round(float(np.clip(base + noise, lo * 0.9, hi * 1.1)), 3)

    data["timestamp"] = datetime.now().strftime("%H:%M:%S")
    return data


def generate_training_data(n_samples=2000):
    """Return (X, y) for model training."""
    X, y = [], []
    half = n_samples // 2

    for _ in range(half):
        row = generate_sensor_reading(failure_mode=False)
        X.append([row["temperature"], row["vibration"],
                  row["pressure"], row["rpm"], row["current"]])
        y.append(0)

    for _ in range(half):
        intensity = np.random.uniform(0.2, 1.0)
        row = generate_sensor_reading(failure_mode=True, failure_intensity=intensity)
        X.append([row["temperature"], row["vibration"],
                  row["pressure"], row["rpm"], row["current"]])
        y.append(1)

    return np.array(X), np.array(y)
