# pricing_engine.py
import json
import os
from pricing_logic.material_db import get_material_cost
from pricing_logic.labor_calc import estimate_labor
from pricing_logic.vat_rules import get_vat_rate

TRANSCRIPT = "Client wants to renovate a small 4m\u00b2 bathroom. They\u2019ll remove the old tiles, redo the plumbing for the shower, replace the toilet, install a vanity, repaint the walls, and lay new ceramic floor tiles. Budget-conscious. Located in Marseille."

TASK_KEYWORDS = {
    "remove_old_tiles": ["remove", "old tiles"],
    "redo_plumbing_shower": ["redo", "plumbing", "shower"],
    "replace_toilet": ["replace", "toilet"],
    "install_vanity": ["install", "vanity"],
    "repaint_walls": ["repaint", "walls"],
    "lay_new_ceramic_floor_tiles": ["ceramic", "floor", "tiles"]
}

CITY_MULTIPLIER = {
    "Marseille": 0.9,
    "Paris": 1.1,
    "default": 1.0
}

MARGIN_RATE = 0.10  # 10%


# --- Parsing Logic ---
def parse_transcript(transcript):
    zone = "bathroom"
    location = "Marseille" if "Marseille" in transcript else "default"
    area = 4  # hardcoded as per transcript
    budget_level = "budget-conscious" if "budget-conscious" in transcript else "standard"

    found_tasks = []
    for task, keywords in TASK_KEYWORDS.items():
        if all(k.lower() in transcript.lower() for k in keywords):
            found_tasks.append(task)

    return {
        "zone": zone,
        "location": location,
        "area_m2": area,
        "budget_level": budget_level,
        "tasks": found_tasks
    }


# --- Quote Generation ---
def build_quote(parsed):
    location = parsed["location"]
    multiplier = CITY_MULTIPLIER.get(location, CITY_MULTIPLIER["default"])

    tasks_output = []
    score_sum = 0

    for task in parsed["tasks"]:
        labor, duration = estimate_labor(task, parsed["area_m2"], location)
        materials = get_material_cost(task, location)
        vat = get_vat_rate(task, location)

        subtotal = (labor + materials) * multiplier
        total_price = subtotal * (1 + MARGIN_RATE + vat / 100)
        confidence = 0.9 if materials and labor else 0.6
        score_sum += confidence

        tasks_output.append({
            "task": task,
            "labor": round(labor, 2),
            "materials": round(materials, 2),
            "estimated_duration": duration,
            "vat_rate": vat,
            "total_price": round(total_price, 2),
            "margin": round(MARGIN_RATE * 100, 2),
            "confidence_score": round(confidence, 2)
        })

    global_score = round(score_sum / len(tasks_output), 2) if tasks_output else 0

    return {
        "zone": parsed["zone"],
        "location": parsed["location"],
        "area_m2": parsed["area_m2"],
        "tasks": tasks_output,
        "global_confidence_score": global_score
    }


if __name__ == "__main__":
    parsed_data = parse_transcript(TRANSCRIPT)
    quote = build_quote(parsed_data)

    os.makedirs("output", exist_ok=True)
    with open("output/sample_quote.json", "w") as f:
        json.dump(quote, f, indent=2)

    print("Quote generated at output/sample_quote.json")
