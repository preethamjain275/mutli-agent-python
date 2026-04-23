import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from data_gen import generate_training_data

FEATURE_NAMES = ["temperature", "vibration", "pressure", "rpm", "current"]


def train_model():
    """Train a Random Forest on synthetic sensor data. Returns (pipeline,)."""
    X, y = generate_training_data(n_samples=3000)

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(
            n_estimators=150,
            max_depth=8,
            random_state=42,
            class_weight="balanced"
        ))
    ])
    pipeline.fit(X, y)
    return pipeline


def predict_failure(pipeline, sensor_data):
    """
    Returns a dict with:
      risk_level      : 0-100 int
      time_to_failure : human string
      failure_type    : string label
      status          : NORMAL / WARNING / CRITICAL
      feature_importance : dict
    """
    features = np.array([[sensor_data[f] for f in FEATURE_NAMES]])
    proba = pipeline.predict_proba(features)[0][1]
    risk_level = int(round(proba * 100))

    # Time to failure estimate
    if risk_level > 80:
        ttf = "< 10 minutes"
    elif risk_level > 60:
        ttf = "10 – 30 minutes"
    elif risk_level > 40:
        ttf = "30 – 60 minutes"
    else:
        ttf = "> 2 hours"

    # Root-cause classification
    temp = sensor_data["temperature"]
    vib  = sensor_data["vibration"]
    pres = sensor_data["pressure"]
    curr = sensor_data["current"]
    rpm  = sensor_data["rpm"]

    if temp > 88 and vib > 0.65:
        ftype = "Thermal + Bearing Failure"
    elif temp > 88:
        ftype = "Thermal Overload"
    elif vib > 0.75:
        ftype = "Bearing Failure"
    elif pres < 82:
        ftype = "Pressure Drop / Leak"
    elif curr > 14:
        ftype = "Electrical Overload"
    elif rpm > 1680:
        ftype = "Over-speed Anomaly"
    else:
        ftype = "Multi-Parameter Anomaly" if risk_level > 30 else "None"

    status = "CRITICAL" if risk_level > 75 else "WARNING" if risk_level > 40 else "NORMAL"

    # Feature importance from RF
    rf = pipeline.named_steps["clf"]
    imp = dict(zip(FEATURE_NAMES, rf.feature_importances_))

    return {
        "risk_level": risk_level,
        "time_to_failure": ttf,
        "failure_type": ftype,
        "status": status,
        "feature_importance": imp,
    }
