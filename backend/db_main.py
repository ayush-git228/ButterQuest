import sqlite3
import os

from backend.subjects import SubjectManager
from backend.topics import TopicManager
from backend.sessions import SessionManager
from backend.achievements import AchievementManager
from backend.points import PointsManager
from backend.scheduling import Scheduler

class Database:
    def __init__(self, db_path="study_app.db"):
        self.db_path = db_path
        self.conn = self._connect()
        self.cursor = self.conn.cursor()
        self._init_tables()

        # Managers: pass self, not raw connection
        self.subjects = SubjectManager(self)
        self.topics = TopicManager(self)
        self.sessions = SessionManager(self)
        self.achievements = AchievementManager(self)
        self.points = PointsManager(self)
        self.schedule = Scheduler(self)

    def _connect(self):
        """Create a connection to the SQLite database."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True) if os.path.dirname(self.db_path) else None
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        return conn

    def _init_tables(self):
        """Create base tables if they don't exist yet."""
        # Subjects table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT,
                deadline TEXT
            )
        """)

        # Topics table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                hours_required REAL DEFAULT 1.0,
                hours_studied REAL DEFAULT 0,
                done INTEGER DEFAULT 0,
                FOREIGN KEY(subject_id) REFERENCES subjects(id)
            )
        """)

        # Points table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS points (
                id INTEGER PRIMARY KEY CHECK (id=1),
                total_points INTEGER DEFAULT 0
            )
        """)
        self.cursor.execute("INSERT OR IGNORE INTO points (id, total_points) VALUES (1, 0)")

        # Achievements table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                earned INTEGER DEFAULT 0
            )
        """)

        # Study log table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT
            )
        """)

        self.conn.commit()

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
            self.conn.commit()

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()