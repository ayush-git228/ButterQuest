# ui/dashboard.py
import ttkbootstrap as tb
from ttkbootstrap.constants import X, LEFT, RIGHT, BOTH, YES
from ui.study_tab import StudyTab
from ui.subjects_tab import SubjectsTab
from ui.schedule_tab import ScheduleTab
from ui.achievements_tab import AchievementsTab
from ui.import_tab import ImportTab
from ui.widgets import XPBar

class StudyAppUI:
    def __init__(self, db):
        self.db = db
        self.root = tb.Window(themename="superhero")
        self.root.title("Study Focus - Gamified Productivity")
        self.root.geometry("1100x700")

        # Header with points, streak, XP bar
        header = tb.Frame(self.root)
        header.pack(fill=X, pady=5)

        self.points_label = tb.Label(
            header,
            text=f"Points: {self.db.points.get_points()}",
            font=("Segoe UI", 12, "bold")
        )
        self.points_label.pack(side=LEFT, padx=15)

        streak = self.db.sessions.get_streak_count()
        self.streak_label = tb.Label(
            header,
            text=f"Streak: {streak} days",
            font=("Segoe UI", 12, "bold")
        )
        self.streak_label.pack(side=LEFT, padx=15)

        self.xp_bar = XPBar(header, current_points=self.db.points.get_points())
        self.xp_bar.pack(side=RIGHT, padx=15, pady=5)

        # Notebook tabs
        self.notebook = tb.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=YES)

        self.study_tab = StudyTab(self.notebook, db, self.refresh_header)
        self.subjects_tab = SubjectsTab(self.notebook, db)
        self.schedule_tab = ScheduleTab(self.notebook, db)
        self.achievements_tab = AchievementsTab(self.notebook, db)
        self.import_tab = ImportTab(self.notebook, db)

        self.notebook.add(self.study_tab.frame, text="Study")
        self.notebook.add(self.subjects_tab.frame, text="Subjects")
        self.notebook.add(self.schedule_tab.frame, text="Schedule")
        self.notebook.add(self.achievements_tab.frame, text="Achievements")
        self.notebook.add(self.import_tab.frame, text="Import")

    def refresh_header(self):
        self.points_label.config(text=f"Points: {self.db.points.get_points()}")
        self.streak_label.config(text=f"Streak: {self.db.sessions.get_streak_count()} days")
        self.xp_bar.update_xp(self.db.points.get_points())

    def run(self):
        self.root.mainloop()