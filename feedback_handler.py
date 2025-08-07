
import json
from datetime import datetime

FEEDBACK_LOG = "feedback_log.json"

def log_feedback(task_id, quote_id, user_type, verdict, comment):
    feedback = {
        "task_id": task_id,
        "quote_id": quote_id,
        "user_type": user_type,
        "verdict": verdict,
        "comment": comment,
        "timestamp": datetime.utcnow().isoformat()
    }
    try:
        with open(FEEDBACK_LOG, "r") as f:
            log = json.load(f)
    except FileNotFoundError:
        log = []

    log.append(feedback)

    with open(FEEDBACK_LOG, "w") as f:
        json.dump(log, f, indent=2)

    return {"status": "logged", "feedback": feedback}

def feedback_impact_analysis(feedback):
    analysis = {}
    if feedback["verdict"].lower() in ["overpriced", "too expensive"]:
        analysis["impact"] = "Reduce confidence or margin in similar future quotes"
    if "material" in feedback["comment"].lower():
        analysis["note"] = "Track recurring material pricing complaints by region"
    if feedback["user_type"] == "contractor":
        analysis["trust_weight"] = 1.2
    else:
        analysis["trust_weight"] = 1.0
    return analysis
