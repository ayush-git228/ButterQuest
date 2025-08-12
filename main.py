# main.py
import tkinter as tk
from ttkbootstrap import Window, Notebook
# Removed wildcard import - not needed as no constants used here

# Import your UI tabs
from ui.study_tab import StudyTab
from ui.subjects_tab import SubjectsTab
from ui.schedule_tab import ScheduleTab
from ui.achievements_tab import AchievementsTab
from ui.import_tab import ImportTab
from ui.widgets import XPBar

# Import your backend DB wrapper (adjust path to your actual file)
from backend.db_main import Database  # Assuming you made db_main.py


class App:
    def __init__(self):
        # Theme window
        self.root = Window(themename="cosmo")
        self.root.title("Butter Quest")
        self.root.geometry("1000x700")

        # Backend DB init
        self.db = Database()

        # Header section with XPBar
        header_frame = tk.Frame(self.root)
        header_frame.pack(fill=tk.X, pady=5)

        self.xp_bar = XPBar(header_frame, current_points=self.db.points.get_points())
        self.xp_bar.pack(side=tk.RIGHT, padx=10)

        self.points_label = tk.Label(header_frame, text=f"Points: {self.db.points.get_points()}",
                                     font=("Segoe UI", 11, "bold"))
        self.points_label.pack(side=tk.RIGHT, padx=10)

        title_label = tk.Label(header_frame, text="📚 Butter Quest",
                               font=("Segoe UI", 16, "bold"))
        title_label.pack(side=tk.LEFT, padx=20)

        # Notebook (tabbed UI) — removed invalid bootstyle param
        tabs = Notebook(self.root)
        tabs.pack(fill=tk.BOTH, expand=True)

        # Tab: Study
        self.study_tab = StudyTab(tabs, self.db, self.refresh_header)
        tabs.add(self.study_tab.frame, text="Study")

        # Tab: Subjects
        self.subjects_tab = SubjectsTab(tabs, self.db)
        tabs.add(self.subjects_tab.frame, text="Subjects")

        # Tab: Schedule
        self.schedule_tab = ScheduleTab(tabs, self.db)
        tabs.add(self.schedule_tab.frame, text="Schedule")

        # Tab: Achievements
        self.achievements_tab = AchievementsTab(tabs, self.db)
        tabs.add(self.achievements_tab.frame, text="Achievements")

        # Tab: Import
        self.import_tab = ImportTab(tabs, self.db)
        tabs.add(self.import_tab.frame, text="Import")

    def refresh_header(self):
        """Refresh points & XP bar."""
        points = self.db.points.get_points()
        self.points_label.config(text=f"Points: {points}")
        self.xp_bar.update_xp(points)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = App()
    app.run()