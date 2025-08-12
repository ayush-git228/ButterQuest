import tkinter as tk
from ttkbootstrap import ttk
from ttkbootstrap.constants import LEFT, RIGHT, BOTH, X

class AchievementsTab:
    def __init__(self, parent, db):
        self.db = db
        self.frame = ttk.Frame(parent)  # Themed frame

        # Title (themed label)
        ttk.Label(
            self.frame,
            text="Achievements",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=10)

        # Container for the list of achievements (plain Tk frame)
        self.list_frame = tk.Frame(self.frame)
        self.list_frame.pack(fill=BOTH, expand=True, padx=15, pady=10)

        self.refresh_list()

    def refresh_list(self):
        """Clear and rebuild the achievements list."""
        for w in self.list_frame.winfo_children():
            w.destroy()

        achievements = self.db.achievements.get_achievements()
        if not achievements:
            ttk.Label(
                self.list_frame,
                text="No achievements found.",
                font=("Segoe UI", 12)
            ).pack()
            return

        for aid, name, desc, earned in achievements:
            # Frame for each achievement entry
            ach_frame = tk.Frame(self.list_frame)
            ach_frame.pack(fill=X, pady=5)

            # Status text instead of bootstyle badge
            status_text = "[Unlocked]" if earned else "[Locked]"

            # Achievement name
            ttk.Label(
                ach_frame,
                text=name,
                font=("Segoe UI", 12, "bold")
            ).pack(side=LEFT, padx=5)

            # Status text (styled by theme defaults)
            ttk.Label(
                ach_frame,
                text=status_text,
                font=("Segoe UI", 10, "italic")
            ).pack(side=RIGHT, padx=5)

            # Description
            ttk.Label(
                self.list_frame,
                text=f"   {desc}",
                font=("Segoe UI", 10),
                anchor="w",
                wraplength=850
            ).pack(fill=X)
