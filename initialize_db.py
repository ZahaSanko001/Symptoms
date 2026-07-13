from database import Database

SAMPLE_SYMPTOMS = [
    "Fever", "Cough", "Headache", "Nausea", "Sore Throat",
    "Fatigue", "Body Ache", "Runny Nose", "Sensitivity to Light", "Sneezing"
]

SAMPLE_DISEASES = [
    {
        "name": "Flu (Influenza)",
        "description": "Flu is a common viral infection affecting the respiratory system.",
        "recommendation": "Get rest, drink plenty of fluids, and consult a doctor if symptoms persist.",
        "symptoms": ["Fever", "Cough", "Fatigue", "Headache", "Body Ache"]
    },
    {
        "name": "Common Cold",
        "description": "The common cold is a mild viral infection of the upper respiratory tract.",
        "recommendation": "Rest, stay hydrated, and consider over-the-counter medications.",
        "symptoms": ["Cough", "Runny Nose", "Sneezing", "Sore Throat"]
    },
    {
        "name": "Migraine",
        "description": "Migraine is a neurological condition causing severe headaches.",
        "recommendation": "Rest in a dark room and consult a healthcare professional if frequent.",
        "symptoms": ["Headache", "Nausea", "Sensitivity to Light"]
    },
    {
        "name": "Allergic Rhinitis",
        "description": "An allergic reaction affecting the nasal passages.",
        "recommendation": "Avoid allergens and consider antihistamines.",
        "symptoms": ["Sneezing", "Runny Nose"]
    }
]


def seed():
    db = Database()
    db.create_tables()

    symptom_ids = {}
    for name in SAMPLE_SYMPTOMS:
        db.execute("INSERT OR IGNORE INTO symptoms (name) VALUES (?)", (name,), commit=True)
        row = db.execute("SELECT id FROM symptoms WHERE name = ?", (name,), fetch="one")
        symptom_ids[name] = row["id"]

    for disease in SAMPLE_DISEASES:
        db.execute(
            "INSERT OR IGNORE INTO diseases (name, description, recommendation) VALUES (?, ?, ?)",
            (disease["name"], disease["description"], disease["recommendation"]),
            commit=True
        )
        row = db.execute("SELECT id FROM diseases WHERE name = ?", (disease["name"],), fetch="one")
        disease_id = row["id"]

        for symptom_name in disease["symptoms"]:
            db.execute(
                "INSERT OR IGNORE INTO disease_symptoms (disease_id, symptom_id, weight) VALUES (?, ?, ?)",
                (disease_id, symptom_ids[symptom_name], 1.0),
                commit=True
            )

    print(f"Database initialized at {db.db_path}")
    print(f"Seeded {len(SAMPLE_SYMPTOMS)} symptoms and {len(SAMPLE_DISEASES)} diseases.")


if __name__ == "__main__":
    seed()