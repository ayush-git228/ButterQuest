# backend/database.py
import sqlite3
from datetime import datetime
from .subjects import SubjectManager
from .topics import TopicManager
from .points import PointsManager
from .achievements import AchievementManager
from .scheduling import Scheduler
from .sessions import SessionManager  # ✅ NEW: import session manager

class StudyAppDatabase:
    def __init__(self, db_name='study_app.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self._setup_tables()

        # Managers (all features)
        self.subjects = SubjectManager(self)
        self.topics = TopicManager(self)
        self.points = PointsManager(self)
        self.achievements = AchievementManager(self)
        self.schedule = Scheduler(self)
        self.sessions = SessionManager(self)  # ✅ NEW: session manager instance

    def _setup_tables(self):
        # Subjects table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY,
                name TEXT,
                color TEXT,
                deadline TEXT
            )
        """)
        # Topics table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY,
                subject_id INTEGER,
                name TEXT,
                hours_required REAL,
                hours_studied REAL DEFAULT 0,
                done INTEGER DEFAULT 0,
                FOREIGN KEY(subject_id) REFERENCES subjects(id)
            )
        """)
        # Points table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS points (
                id INTEGER PRIMARY KEY,
                total_points INTEGER
            )
        """)
        # Achievements table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY,
                name TEXT,
                description TEXT,
                earned INTEGER DEFAULT 0
            )
        """)
        # Study log table – ✅ NEW for streak tracking
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_log (
                id INTEGER PRIMARY KEY,
                date TEXT
            )
        """)
        self.commit()

        # Initialize points if missing
        if not self.cursor.execute("SELECT * FROM points").fetchone():
            self.cursor.execute("INSERT INTO points(total_points) VALUES (0)")
            self.commit()

        # Initialize achievements if missing
        ach_count = self.cursor.execute("SELECT COUNT(*) FROM achievements").fetchone()[0]
        if ach_count == 0:
            achievement_data = [
                ("First Steps", "Complete your first study session", 0),
                ("Subject Master", "Complete all topics in a subject", 0),
                ("Marathon Runner", "Study for more than 5 hours in a day", 0),
                ("Focused Mind", "Complete a study session without distractions", 0),
                ("Speed Learner", "Complete a topic in less than half the estimated time", 0),
                ("Quest Champion", "Earn over 1000 points", 0),
                ("Consistency King", "Study for 7 consecutive days", 0),
                ("Distraction Slayer", "Successfully recover from 5 distractions", 0)
            ]
            for name, desc, earned in achievement_data:
                self.cursor.execute(
                    "INSERT INTO achievements(name, description, earned) VALUES (?,?,?)",
                    (name, desc, earned)
                )
            self.commit()

    def commit(self):
        """Commit database changes."""
        self.conn.commit()

    def close(self):
        """Close the database connection."""
        self.conn.close()