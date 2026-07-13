import json
from database import Database

MIN_WEIGHT = 0.1
MAX_WEIGHT = 3.0
FEEDBACK_STEP = 0.15  # how much a single feedback nudges a symptom's weight


class InferenceEngine:
    """
    Rule-based inference engine.

    Rules live in the disease_symptoms table as (disease, symptom, weight).
    Confidence = (sum of weights of matched symptoms) / (sum of weights of all
    symptoms for that disease) * 100.

    Feedback ("was this diagnosis correct?") nudges the weight of every matched
    symptom-disease rule up or down, so the knowledge base adapts over time
    instead of staying static.
    """

    def __init__(self):
        self.db = Database()

    def get_all_symptoms(self):
        rows = self.db.execute("SELECT name FROM symptoms ORDER BY name", fetch="all")
        return [r["name"] for r in rows]

    def diagnose(self, selected_symptoms):
        """Returns a list of result dicts sorted by confidence, descending."""
        selected = set(selected_symptoms)
        diseases = self.db.execute(
            "SELECT id, name, description, recommendation FROM diseases", fetch="all"
        )

        results = []
        for disease in diseases:
            rules = self.db.execute(
                """SELECT s.name AS symptom, ds.weight AS weight
                   FROM disease_symptoms ds
                   JOIN symptoms s ON s.id = ds.symptom_id
                   WHERE ds.disease_id = ?""",
                (disease["id"],), fetch="all"
            )
            if not rules:
                continue

            matched = [r for r in rules if r["symptom"] in selected]
            if not matched:
                continue

            total_weight = sum(r["weight"] for r in rules)
            matched_weight = sum(r["weight"] for r in matched)
            confidence = round((matched_weight / total_weight) * 100, 1)

            results.append({
                "disease_id": disease["id"],
                "disease": disease["name"],
                "confidence": confidence,
                "description": disease["description"],
                "recommendation": disease["recommendation"],
                "matched_symptoms": [r["symptom"] for r in matched],
            })

        results.sort(key=lambda x: x["confidence"], reverse=True)
        return results

    def record_feedback(self, disease_id, selected_symptoms, was_correct):
        """
        Adjusts weights for the matched symptom-disease rules based on user
        feedback, and logs the event. Confirmed diagnoses reinforce the
        matched symptoms; rejected ones weaken them.
        """
        selected = set(selected_symptoms)

        rules = self.db.execute(
            "SELECT symptom_id, weight FROM disease_symptoms WHERE disease_id = ?",
            (disease_id,), fetch="all"
        )
        name_rows = self.db.execute("SELECT id, name FROM symptoms", fetch="all")
        id_to_name = {r["id"]: r["name"] for r in name_rows}

        for rule in rules:
            symptom_name = id_to_name.get(rule["symptom_id"])
            if symptom_name not in selected:
                continue

            delta = FEEDBACK_STEP if was_correct else -FEEDBACK_STEP
            new_weight = max(MIN_WEIGHT, min(MAX_WEIGHT, rule["weight"] + delta))

            self.db.execute(
                "UPDATE disease_symptoms SET weight = ? WHERE disease_id = ? AND symptom_id = ?",
                (new_weight, disease_id, rule["symptom_id"]),
                commit=True
            )

        self.db.execute(
            "INSERT INTO feedback_log (disease_id, selected_symptoms, was_correct) VALUES (?, ?, ?)",
            (disease_id, json.dumps(sorted(selected)), 1 if was_correct else 0),
            commit=True
        )

    def add_new_rule(self, disease_name, description, recommendation, symptom_names):
        """
        Adds a brand-new disease (or extends an existing one) to the knowledge
        base, creating any symptoms that don't already exist. Useful for a
        future "teach the system a new disease" admin screen.
        """
        self.db.execute(
            "INSERT OR IGNORE INTO diseases (name, description, recommendation) VALUES (?, ?, ?)",
            (disease_name, description, recommendation), commit=True
        )
        disease_row = self.db.execute(
            "SELECT id FROM diseases WHERE name = ?", (disease_name,), fetch="one"
        )
        disease_id = disease_row["id"]

        for symptom_name in symptom_names:
            self.db.execute(
                "INSERT OR IGNORE INTO symptoms (name) VALUES (?)", (symptom_name,), commit=True
            )
            symptom_row = self.db.execute(
                "SELECT id FROM symptoms WHERE name = ?", (symptom_name,), fetch="one"
            )
            self.db.execute(
                "INSERT OR IGNORE INTO disease_symptoms (disease_id, symptom_id, weight) VALUES (?, ?, ?)",
                (disease_id, symptom_row["id"], 1.0), commit=True
            )

        return disease_id