import os

def get_llm_explanation(sensor_data, prediction, question=None, api_key=""):
    """
    Call Groq (Llama3) for an explanation.
    Falls back to smart template if no key provided.
    """
    key = api_key or os.getenv("GROQ_API_KEY", "")

    if key and key != "your_groq_api_key_here":
        return _call_groq(key, sensor_data, prediction, question)
    else:
        return _fallback(sensor_data, prediction, question)


def _call_groq(api_key, sensor_data, prediction, question):
    try:
        from groq import Groq
        client = Groq(api_key=api_key)

        system = (
            "You are ARIA (Advanced Reasoning Industrial Assistant), "
            "an expert AI factory engineer. "
            "Analyze sensor data, explain faults concisely, and recommend actions. "
            "Respond in 2-3 sentences only. Be technical, precise, and clear."
        )

        sensor_str = (
            f"Temperature: {sensor_data['temperature']:.1f}°C | "
            f"Vibration: {sensor_data['vibration']:.3f} mm/s | "
            f"Pressure: {sensor_data['pressure']:.1f} PSI | "
            f"RPM: {sensor_data['rpm']:.0f} | "
            f"Current: {sensor_data['current']:.1f} A"
        )
        pred_str = (
            f"ML Risk: {prediction['risk_level']}% | "
            f"Type: {prediction['failure_type']} | "
            f"TTF: {prediction['time_to_failure']}"
        )

        if question:
            user_msg = f"Sensor readings: {sensor_str}\n{pred_str}\nEngineer asks: {question}"
        else:
            user_msg = f"Diagnose: {sensor_str}\n{pred_str}"

        resp = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user_msg},
            ],
            max_tokens=180,
            temperature=0.65,
        )
        return resp.choices[0].message.content.strip()

    except Exception as e:
        return _fallback(sensor_data, prediction, question)


def _fallback(sensor_data, prediction, question):
    """Smart template responses – works without any API key."""
    risk  = prediction["risk_level"]
    ftype = prediction["failure_type"]
    temp  = sensor_data["temperature"]
    vib   = sensor_data["vibration"]
    ttf   = prediction["time_to_failure"]

    if question:
        q = question.lower()
        if any(w in q for w in ["why", "stop", "cause", "reason"]):
            if risk > 70:
                return (f"🚨 {ftype} is the root cause. Temperature reached {temp:.1f}°C while "
                        f"vibration spiked to {vib:.3f} mm/s — both exceeding safe thresholds. "
                        f"Estimated time to failure: {ttf}. Immediate intervention required.")
            else:
                return (f"✅ No fault detected. All parameters within normal limits. "
                        f"Current risk index is {risk}% — continuous monitoring active.")
        elif any(w in q for w in ["action", "do", "fix", "solve", "recommendation"]):
            if risk > 70:
                return (f"⚙️ Immediate actions: Reduce load by 40%, activate emergency cooling, "
                        f"isolate bearing assembly. Alert maintenance supervisor. "
                        f"Failure window: {ttf}.")
            elif risk > 40:
                return (f"⚠️ Precautionary actions: Reduce load by 20%, increase sensor polling "
                        f"to 5-second intervals, schedule inspection within 1 hour.")
            else:
                return "✅ No action needed. System is operating normally. Maintain current parameters."
        elif any(w in q for w in ["risk", "percent", "probability"]):
            return (f"📊 Current failure probability: {risk}%. "
                    f"Computed by Random Forest classifier using 5 sensor streams. "
                    f"{'Primary driver: ' + ftype if risk > 30 else 'All parameters normal.'}")
        else:
            return (f"ARIA analysis — Risk: {risk}% | Status: {prediction['status']} | "
                    f"{ftype if ftype != 'None' else 'All systems nominal'}. "
                    f"Temperature: {temp:.1f}°C, Vibration: {vib:.3f} mm/s.")

    # Auto-diagnosis
    if risk > 75:
        return (f"🚨 CRITICAL ALERT: {ftype} detected with {risk}% confidence. "
                f"Temperature at {temp:.1f}°C and vibration at {vib:.3f} mm/s indicate imminent failure. "
                f"Estimated time to failure: {ttf}. Load reduction and maintenance dispatch initiated.")
    elif risk > 40:
        return (f"⚠️ WARNING: Early-stage {ftype} pattern detected ({risk}% risk). "
                f"Temperature trending upward at {temp:.1f}°C. "
                f"Recommend load reduction and scheduled inspection within {ttf}.")
    else:
        return (f"✅ System nominal. All 5 sensor parameters within safe operating ranges. "
                f"Temperature stable at {temp:.1f}°C, vibration at {vib:.3f} mm/s. "
                f"Failure risk: {risk}%. Next automated check in 30 seconds.")
