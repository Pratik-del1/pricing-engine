
import random
from app.semantic_search import semantic_material_search

# Simulated labor cost + duration per task type
TASK_LIBRARY = {
    "install tile": {"labor_cost": 200, "duration": "1 day"},
    "apply adhesive": {"labor_cost": 100, "duration": "0.5 day"},
    "paint walls": {"labor_cost": 150, "duration": "0.5 day"},
    "redo plumbing": {"labor_cost": 300, "duration": "2 days"},
}

VAT_RATE = 0.10
MARGIN_RATE = 0.25

def detect_tasks(transcript):
    transcript = transcript.lower()
    tasks = []
    if "tile" in transcript: tasks.append("install tile")
    if "adhesive" in transcript or "glue" in transcript: tasks.append("apply adhesive")
    if "paint" in transcript: tasks.append("paint walls")
    if "plumbing" in transcript: tasks.append("redo plumbing")
    return tasks

def generate_quote(transcript):
    tasks = detect_tasks(transcript)
    location = "Île-de-France" if "paris" in transcript.lower() else "PACA" if "marseille" in transcript.lower() else None

    proposal = []
    total = 0
    for task in tasks:
        materials = semantic_material_search(task, region=location)
        mat_price = sum(m["unit_price"] for m in materials if m.get("unit_price")) if materials else 0
        labor = TASK_LIBRARY.get(task, {"labor_cost": 150, "duration": "1 day"})
        base_price = labor["labor_cost"] + mat_price
        total_price = base_price * (1 + MARGIN_RATE + VAT_RATE)
        proposal.append({
            "label": task.title(),
            "materials": materials,
            "estimated_duration": labor["duration"],
            "margin_protected_price": round(total_price, 2),
            "confidence_score": round(random.uniform(0.7, 0.95), 2)
        })
        total += total_price

    return {
        "tasks": proposal,
        "total_estimate": round(total, 2)
    }
