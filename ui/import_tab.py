import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as tb
from ttkbootstrap.constants import X
from utils.pdf_import import extract_topics_with_hours

class ImportTab:
    def __init__(self, parent, db):
        self.db = db
        self.frame = tb.Frame(parent)

        tb.Label(
            self.frame,
            text="Import Topics",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=10)

        # Subject select
        sel_frame = tb.Frame(self.frame)
        sel_frame.pack(pady=5)

        tb.Label(sel_frame, text="Select Subject:").pack(side=tk.LEFT, padx=5)

        self.subject_var = tk.StringVar()
        self.subject_combo = tb.Combobox(
            sel_frame,
            textvariable=self.subject_var,
            state="readonly",
            width=30
        )
        self.subject_combo.pack(side=tk.LEFT, padx=5)
        self.refresh_subjects()

        # Text import area
        tb.Label(
            self.frame,
            text="Paste Topics (one per line, optionally ' - X hrs'):",
            anchor="w"
        ).pack(fill=X, padx=10, pady=5)

        self.text_input = tb.Text(self.frame, height=10, width=70)
        self.text_input.pack(padx=10, pady=5)

        # Import from Text (no bootstyle)
        tb.Button(
            self.frame,
            text="Import from Text",
            command=self.import_from_text
        ).pack(pady=5)

        # Import from PDF (no bootstyle)
        tb.Button(
            self.frame,
            text="Import from PDF",
            command=self.import_from_pdf
        ).pack(pady=5)

    def refresh_subjects(self):
        subjects = self.db.subjects.get_subjects()
        names = [s['name'] for s in subjects]
        self.subject_combo['values'] = names
        if names:
            self.subject_combo.current(0)

    def import_from_text(self):
        subj_name = self.subject_var.get()
        subj = next((s for s in self.db.subjects.get_subjects() if s['name'] == subj_name), None)
        if not subj:
            messagebox.showerror("Error", "Please select a subject.")
            return

        lines = self.text_input.get("1.0", tk.END).strip().split("\n")
        added_count = 0
        for line in lines:
            if not line.strip():
                continue
            name, hrs = self.parse_topic_line(line.strip())
            if self.db.topics.add_topic(subj['id'], name, hrs):
                added_count += 1

        messagebox.showinfo("Import Complete", f"Imported {added_count} topics.")

    def import_from_pdf(self):
        subj_name = self.subject_var.get()
        subj = next((s for s in self.db.subjects.get_subjects() if s['name'] == subj_name), None)
        if not subj:
            messagebox.showerror("Error", "Please select a subject.")
            return

        path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if not path:
            return

        topics = extract_topics_with_hours(path)
        added_count = 0
        for name, hrs in topics:
            if self.db.topics.add_topic(subj['id'], name, hrs):
                added_count += 1

        messagebox.showinfo("Import Complete", f"Imported {added_count} topics from PDF.")

    @staticmethod
    def parse_topic_line(line):
        """
        Parse line like 'Chapter 1 - 1.5 hrs' and return (name, hours)
        If no hours given, default to 1.
        """
        parts = line.split("-")
        if len(parts) >= 2 and "hr" in parts[1].lower():
            try:
                hrs = float(parts[1].lower().replace("hrs", "").replace("hr", "").strip())
            except Exception:
                hrs = 1.0
            return parts[0].strip(), hrs
        else:
            return line.strip(), 1.0