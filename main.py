import tkinter as tk
from tkinter import ttk, messagebox


class MedicalExpertSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Rule-Based Medical Expert System")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        # Knowledge Base
        self.diseases = {
            "Flu (Influenza)": {
                "symptoms": {"Fever", "Cough", "Fatigue", "Headache", "Body Ache"},
                "description": "Flu is a common viral infection affecting the respiratory system.",
                "recommendation": "Get rest, drink plenty of fluids, and consult a doctor if symptoms persist."
            },
            "Common Cold": {
                "symptoms": {"Cough", "Runny Nose", "Sneezing", "Sore Throat"},
                "description": "The common cold is a mild viral infection of the upper respiratory tract.",
                "recommendation": "Rest, stay hydrated, and consider over-the-counter medications."
            },
            "Migraine": {
                "symptoms": {"Headache", "Nausea", "Sensitivity to Light"},
                "description": "Migraine is a neurological condition causing severe headaches.",
                "recommendation": "Rest in a dark room and consult a healthcare professional if frequent."
            },
            "Allergic Rhinitis": {
                "symptoms": {"Sneezing", "Runny Nose"},
                "description": "An allergic reaction affecting the nasal passages.",
                "recommendation": "Avoid allergens and consider antihistamines."
            }
        }

        self.symptoms = [
            "Fever",
            "Cough",
            "Headache",
            "Nausea",
            "Sore Throat",
            "Fatigue",
            "Body Ache",
            "Runny Nose",
            "Sensitivity to Light",
            "Sneezing"
        ]

        self.vars = {}
        self.create_main_screen()

    def create_main_screen(self):
        title = tk.Label(
            self.root,
            text="Rule-Based Medical Expert System",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=15)

        subtitle = tk.Label(
            self.root,
            text="Preliminary Diagnosis Based on Symptoms",
            font=("Arial", 12),
            fg="green"
        )
        subtitle.pack()

        frame = ttk.LabelFrame(self.root, text="Select Your Symptoms")
        frame.pack(padx=20, pady=20, fill="both", expand=True)

        for i, symptom in enumerate(self.symptoms):
            var = tk.BooleanVar()
            self.vars[symptom] = var

            cb = ttk.Checkbutton(
                frame,
                text=symptom,
                variable=var
            )

            row = i % 5
            col = i // 5

            cb.grid(row=row, column=col, sticky="w", padx=20, pady=10)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="Check Diagnosis",
            command=self.check_diagnosis,
            bg="green",
            fg="white",
            width=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            btn_frame,
            text="Clear",
            command=self.clear_selection,
            bg="blue",
            fg="white",
            width=15
        ).grid(row=0, column=1, padx=10)

        tk.Button(
            btn_frame,
            text="Exit",
            command=self.root.quit,
            bg="red",
            fg="white",
            width=15
        ).grid(row=0, column=2, padx=10)

    def clear_selection(self):
        for var in self.vars.values():
            var.set(False)

    def check_diagnosis(self):
        selected = {
            symptom
            for symptom, var in self.vars.items()
            if var.get()
        }

        if not selected:
            messagebox.showwarning(
                "No Symptoms",
                "Please select at least one symptom."
            )
            return

        results = []

        for disease, info in self.diseases.items():
            disease_symptoms = info["symptoms"]

            matched = len(selected & disease_symptoms)

            if matched > 0:
                confidence = int(
                    (matched / len(disease_symptoms)) * 100
                )

                results.append(
                    (
                        disease,
                        confidence,
                        info["description"],
                        info["recommendation"]
                    )
                )

        if not results:
            messagebox.showinfo(
                "No Match",
                "No possible diagnosis found."
            )
            return

        results.sort(key=lambda x: x[1], reverse=True)

        self.show_results(results)

    def show_results(self, results):
        result_window = tk.Toplevel(self.root)
        result_window.title("Diagnosis Result")
        result_window.geometry("600x450")

        tk.Label(
            result_window,
            text="Diagnosis Result",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        best = results[0]

        tk.Label(
            result_window,
            text=f"Most Possible Disease:\n{best[0]}",
            font=("Arial", 16, "bold"),
            fg="darkgreen"
        ).pack(pady=10)

        tk.Label(
            result_window,
            text=f"Confidence Level: {best[1]}%",
            font=("Arial", 12)
        ).pack()

        tk.Label(
            result_window,
            text="\nOther Possible Diagnoses:",
            font=("Arial", 12, "bold")
        ).pack()

        text = tk.Text(
            result_window,
            height=12,
            wrap="word"
        )
        text.pack(
            padx=15,
            pady=10,
            fill="both",
            expand=True
        )

        for disease, confidence, desc, rec in results:
            text.insert(
                tk.END,
                f"Disease: {disease}\n"
                f"Confidence: {confidence}%\n"
                f"Description: {desc}\n"
                f"Recommendation: {rec}\n\n"
            )

        text.config(state="disabled")

        btn_frame = tk.Frame(result_window)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="Check Another",
            command=result_window.destroy,
            bg="blue",
            fg="white",
            width=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            btn_frame,
            text="Exit",
            command=self.root.quit,
            bg="red",
            fg="white",
            width=15
        ).grid(row=0, column=1, padx=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = MedicalExpertSystem(root)
    root.mainloop()