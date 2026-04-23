from datetime import datetime
from data_gen import generate_sensor_reading
from ml_model import predict_failure
from llm_brain import get_llm_explanation


class FactoryAgentSystem:
    """
    4-Agent pipeline:
      1. MonitoringAgent  – collects sensor data
      2. PredictionAgent  – runs ML model
      3. DecisionAgent    – LLM-powered reasoning
      4. ActionAgent      – executes simulated actions
    """

    def __init__(self, pipeline):
        self.pipeline = pipeline

    # ── Agent 1 ──────────────────────────────────────────────────
    def monitoring_agent(self, failure_mode=False, failure_intensity=0.5):
        """Collect sensor snapshot."""
        data = generate_sensor_reading(failure_mode, failure_intensity)
        data["_agent"] = "MonitoringAgent ✅"
        return data

    # ── Agent 2 ──────────────────────────────────────────────────
    def prediction_agent(self, sensor_data):
        """Run ML model and return prediction dict."""
        result = predict_failure(self.pipeline, sensor_data)
        result["_agent"] = "PredictionAgent ✅"
        return result

    # ── Agent 3 ──────────────────────────────────────────────────
    def decision_agent(self, sensor_data, prediction, question=None, api_key=""):
        """Ask LLM to reason about the situation."""
        explanation = get_llm_explanation(sensor_data, prediction, question, api_key)
        return explanation

    # ── Agent 4 ──────────────────────────────────────────────────
    def action_agent(self, prediction):
        """Decide and simulate automated remediation actions."""
        risk = prediction["risk_level"]
        ts   = datetime.now().strftime("%H:%M:%S")
        actions = []

        if risk > 75:
            actions = [
                {"time": ts, "msg": "Load reduced by 40%",          "level": "critical"},
                {"time": ts, "msg": "Emergency cooling activated",   "level": "critical"},
                {"time": ts, "msg": "Maintenance team alerted",      "level": "critical"},
                {"time": ts, "msg": "Safety log entry created",      "level": "info"},
                {"time": ts, "msg": "Backup machine switched on",    "level": "warning"},
            ]
        elif risk > 40:
            actions = [
                {"time": ts, "msg": "Load reduced by 20%",           "level": "warning"},
                {"time": ts, "msg": "Monitoring interval → 5 sec",   "level": "warning"},
                {"time": ts, "msg": "Inspection ticket raised",       "level": "info"},
            ]
        else:
            actions = [
                {"time": ts, "msg": "System health check passed",    "level": "normal"},
            ]

        return actions

    # ── Full cycle ────────────────────────────────────────────────
    def run_cycle(self, failure_mode=False, failure_intensity=0.5,
                  question=None, api_key=""):
        sensor_data = self.monitoring_agent(failure_mode, failure_intensity)
        prediction  = self.prediction_agent(sensor_data)
        explanation = self.decision_agent(sensor_data, prediction, question, api_key)
        actions     = self.action_agent(prediction)

        return {
            "sensor_data": sensor_data,
            "prediction":  prediction,
            "explanation": explanation,
            "actions":     actions,
        }
