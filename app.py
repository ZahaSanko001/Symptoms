import tkinter as tk
from tkinter import ttk, messagebox

from database import Database
from inference import InferenceEngine


class MedicalExpertSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Rule-Based Medical Expert System")
        self.root.geometry("700x520")
        self.root.resizable(False, False)

        # Make sure the DB and tables exist even if initialize_db.py was never run
        Database().create_tables()

        self.engine = InferenceEngine()
        self.symptoms = self.engine.get_all_symptoms()

        if not self.symptoms:
            messagebox.showwarning(
                "Empty Knowledge Base",
                "No symptoms found in the database.\n"
                "Run initialize_db.py first to seed sample data."
            )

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

            cb = ttk.Checkbutton(frame, text=symptom, variable=var)

            row = i % 5
            col = i // 5
            cb.grid(row=row, column=col, sticky="w", padx=20, pady=10)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame, text="Check Diagnosis", command=self.check_diagnosis,
            bg="green", fg="white", width=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            btn_frame, text="Clear", command=self.clear_selection,
            bg="blue", fg="white", width=15
        ).grid(row=0, column=1, padx=10)

        tk.Button(
            btn_frame, text="Exit", command=self.root.quit,
            bg="red", fg="white", width=15
        ).grid(row=0, column=2, padx=10)

    def clear_selection(self):
        for var in self.vars.values():
            var.set(False)

    def check_diagnosis(self):
        selected = {symptom for symptom, var in self.vars.items() if var.get()}

        if not selected:
            messagebox.showwarning("No Symptoms", "Please select at least one symptom.")
            return

        results = self.engine.diagnose(selected)

        if not results:
            messagebox.showinfo("No Match", "No possible diagnosis found.")
            return

        self.show_results(results, selected)

    def show_results(self, results, selected_symptoms):
        result_window = tk.Toplevel(self.root)
        result_window.title("Diagnosis Result")
        result_window.geometry("600x500")

        tk.Label(
            result_window, text="Diagnosis Result", font=("Arial", 18, "bold")
        ).pack(pady=10)

        best = results[0]

        tk.Label(
            result_window,
            text=f"Most Possible Disease:\n{best['disease']}",
            font=("Arial", 16, "bold"),
            fg="darkgreen"
        ).pack(pady=10)

        tk.Label(
            result_window, text=f"Confidence Level: {best['confidence']}%", font=("Arial", 12)
        ).pack()

        tk.Label(
            result_window, text="\nOther Possible Diagnoses:", font=("Arial", 12, "bold")
        ).pack()

        text = tk.Text(result_window, height=10, wrap="word")
        text.pack(padx=15, pady=10, fill="both", expand=True)

        for r in results:
            text.insert(
                tk.END,
                f"Disease: {r['disease']}\n"
                f"Confidence: {r['confidence']}%\n"
                f"Description: {r['description']}\n"
                f"Recommendation: {r['recommendation']}\n\n"
            )
        text.config(state="disabled")

        # --- Feedback section: this is what lets the knowledge base learn ---
        feedback_frame = ttk.LabelFrame(result_window, text="Was this diagnosis correct?")
        feedback_frame.pack(padx=15, pady=(0, 10), fill="x")

        tk.Label(
            feedback_frame,
            text=f"Confirming or rejecting '{best['disease']}' updates the system's rule weights.",
            font=("Arial", 9),
            wraplength=550,
            justify="left"
        ).pack(padx=10, pady=(8, 4), anchor="w")

        fb_btn_frame = tk.Frame(feedback_frame)
        fb_btn_frame.pack(pady=(0, 8))

        def give_feedback(was_correct):
            self.engine.record_feedback(best["disease_id"], selected_symptoms, was_correct)
            messagebox.showinfo(
                "Thanks!",
                "Feedback recorded. The system has updated its symptom weights."
            )
            for widget in fb_btn_frame.winfo_children():
                widget.config(state="disabled")

        tk.Button(
            fb_btn_frame, text="Yes, correct", command=lambda: give_feedback(True),
            bg="green", fg="white", width=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            fb_btn_frame, text="No, incorrect", command=lambda: give_feedback(False),
            bg="red", fg="white", width=15
        ).grid(row=0, column=1, padx=10)

        btn_frame = tk.Frame(result_window)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame, text="Check Another", command=result_window.destroy,
            bg="blue", fg="white", width=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            btn_frame, text="Exit", command=self.root.quit,
            bg="red", fg="white", width=15
        ).grid(row=0, column=1, padx=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = MedicalExpertSystem(root)
    root.mainloop()