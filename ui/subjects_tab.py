# ui/subjects_tab.py
import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
from ui.widgets import ProgressRing

class SubjectsTab:
    def __init__(self, parent, db):
        self.db = db
        self.current_subject_name = None  # Prevent AttributeError
        self.frame = ttk.Frame(parent)

        # Define some custom styles (no ttkbootstrap needed)
        style = ttk.Style()
        style.configure("Success.TButton", foreground="white", background="green")
        style.map("Success.TButton", background=[("active", "#006400")])
        style.configure("Info.TButton", foreground="white", background="blue")
        style.map("Info.TButton", background=[("active", "#00008B")])
        style.configure("Warning.TButton", foreground="black", background="orange")
        style.map("Warning.TButton", background=[("active", "#FF8C00")])
        style.configure("Secondary.TButton", foreground="black", background="lightgray")
        style.map("Secondary.TButton", background=[("active", "#A9A9A9")])

        # Main layout frames
        self.subjects_frame = ttk.Frame(self.frame)
        self.subjects_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.topics_frame = ttk.Frame(self.frame)
        self.topics_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Subjects header
        ttk.Label(self.subjects_frame, text="Subjects", font=("Segoe UI", 14, "bold")).pack(pady=5)
        ttk.Button(self.subjects_frame, text="Add Subject", style="Success.TButton",
                   command=self.add_subject).pack(pady=5)

        # Topics header
        ttk.Label(self.topics_frame, text="Topics", font=("Segoe UI", 14, "bold")).pack(pady=5)
        ttk.Button(self.topics_frame, text="Add Topic", style="Info.TButton",
                   command=self.add_topic).pack(pady=5)

        self.refresh_subjects()

    # ----------------
    # Subjects
    # ----------------
    def refresh_subjects(self):
        # Clear old widgets (except the header and add button)
        for w in self.subjects_frame.winfo_children():
            if isinstance(w, ttk.Frame):
                w.destroy()

        subjects = self.db.subjects.get_subjects_with_progress()
        for subj in subjects:
            sf = ttk.Frame(self.subjects_frame)
            sf.pack(fill=tk.X, pady=4)

            # Progress ring
            ring = ProgressRing(sf, size=50, progress=subj['progress'], color=subj['color'])
            ring.pack(side=tk.LEFT, padx=5)

            # Name & deadline
            lbl = ttk.Label(sf, text=f"{subj['name']}\nDeadline: {subj['deadline'] or 'None'}", anchor="w")
            lbl.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

            # Buttons
            ttk.Button(sf, text="Edit", style="Warning.TButton",
                       command=lambda n=subj['name']: self.edit_subject(n)).pack(side=tk.LEFT, padx=2)
            ttk.Button(sf, text="Deadline", style="Info.TButton",
                       command=lambda n=subj['name']: self.set_deadline(n)).pack(side=tk.LEFT, padx=2)
            ttk.Button(sf, text="View", style="Secondary.TButton",
                       command=lambda sid=subj['name']: self.show_topics(sid)).pack(side=tk.LEFT, padx=2)

    def add_subject(self):
        name = simpledialog.askstring("Add Subject", "Enter subject name:")
        if name:
            if self.db.subjects.add_subject(name):
                messagebox.showinfo("Success", f"Subject '{name}' added!")
                self.refresh_subjects()
            else:
                messagebox.showerror("Error", "Could not add subject.")

    def edit_subject(self, old_name):
        new_name = simpledialog.askstring("Edit Subject", "Enter new subject name:", initialvalue=old_name)
        if new_name:
            if self.db.subjects.edit_subject(old_name, new_name):
                messagebox.showinfo("Success", "Subject updated!")
                self.refresh_subjects()
            else:
                messagebox.showerror("Error", "Could not update subject.")

    def set_deadline(self, subject_name):
        win = tk.Toplevel(self.frame)
        win.title(f"Set Deadline for {subject_name}")
        ttk.Label(win, text="Select deadline:").pack(pady=5)

        # DateEntry replaced with ttk.Entry for simplicity (no ttkbootstrap)
        cal_var = tk.StringVar()
        cal_entry = ttk.Entry(win, textvariable=cal_var)
        cal_entry.pack(pady=5)

        def save_deadline():
            if self.db.subjects.set_deadline(subject_name, cal_var.get()):
                messagebox.showinfo("Success", "Deadline set!")
                self.refresh_subjects()
                win.destroy()
            else:
                messagebox.showerror("Error", "Invalid date format (YYYY-MM-DD).")

        ttk.Button(win, text="Save", style="Success.TButton", command=save_deadline).pack(pady=5)

    # ----------------
    # Topics
    # ----------------
    def show_topics(self, subject_name):
        self.current_subject_name = subject_name  # Set the current subject
        # Clear topic list except header/add button
        for w in self.topics_frame.winfo_children():
            if isinstance(w, ttk.Frame):
                w.destroy()

        subj = next((s for s in self.db.subjects.get_subjects() if s['name'] == subject_name), None)
        if not subj:
            return
        topics = self.db.topics.get_topics(subj['id'])
        for tid, name, hrs_req, hrs_studied, done in topics:
            tf = ttk.Frame(self.topics_frame)
            tf.pack(fill=tk.X, pady=2)
            ttk.Label(tf, text=f"{name} ({hrs_studied}/{hrs_req} hrs)", anchor="w").pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
            cb_var = tk.BooleanVar(value=bool(done))
            cb = ttk.Checkbutton(tf, variable=cb_var, command=lambda t=tid, v=cb_var: self.toggle_topic_done(t, v))
            cb.pack(side=tk.RIGHT)
            ttk.Button(tf, text="Edit", style="Warning.TButton",
                       command=lambda id=tid, n=name, hrs=hrs_req: self.edit_topic(id, n, hrs)).pack(side=tk.RIGHT, padx=2)

    def add_topic(self):
        if not self.current_subject_name:
            messagebox.showerror("Error", "Select a subject first.")
            return
        subj = next((s for s in self.db.subjects.get_subjects() if s['name'] == self.current_subject_name), None)
        if not subj:
            return
        name = simpledialog.askstring("Add Topic", "Enter topic name:")
        hrs = simpledialog.askfloat("Add Topic", "Enter hours required:")
        if name and hrs:
            if self.db.topics.add_topic(subj['id'], name, hrs):
                messagebox.showinfo("Success", "Topic added!")
                self.show_topics(self.current_subject_name)

    def edit_topic(self, topic_id, name, hrs):
        new_name = simpledialog.askstring("Edit Topic", "Enter new topic name:", initialvalue=name)
        new_hrs = simpledialog.askfloat("Edit Topic", "Enter new required hours:", initialvalue=hrs)
        if new_name and new_hrs is not None:
            if self.db.topics.edit_topic(topic_id, new_name, new_hrs):
                messagebox.showinfo("Success", "Topic updated!")
                self.show_topics(self.current_subject_name)

    def toggle_topic_done(self, topic_id, var):
        self.db.topics.update_checklist({topic_id: var.get()})
        # Optional: refresh subjects progress
        self.refresh_subjects()