# backend/sessions.py
from datetime import datetime, timedelta

class SessionManager:
    def __init__(self, db):
        self.db = db

    def log_session(self, topic_id: int, duration_minutes: float, distraction_free: bool, points_earned: int):
        """
        Log a completed study session in the study_log table.
        Also awards points and updates streak automatically.
        """

        today = datetime.now().strftime("%Y-%m-%d")

        # Insert into study_log
        self.db.cursor.execute("""
            INSERT INTO study_log (date) VALUES (?)
        """, (today,))
        self.db.commit()

        # Add points
        self.db.points.add_points(points_earned)

        # Mark achievement for first study session
        if self.get_total_sessions() == 1:
            self.db.achievements.unlock_achievement("First Steps")

        # Check if under 5 interruptions for "Focused Mind"
        if distraction_free:
            self.db.achievements.unlock_achievement("Focused Mind")

        # Check streaks for "Consistency King"
        if self.get_streak_count() >= 7:
            self.db.achievements.unlock_achievement("Consistency King")

    def get_streak_count(self) -> int:
        """
        Calculate the current streak of consecutive study days.
        """
        rows = self.db.cursor.execute("""
            SELECT DISTINCT date FROM study_log ORDER BY date DESC
        """).fetchall()
        if not rows:
            return 0

        # Convert to date objects
        dates = [datetime.strptime(r[0], "%Y-%m-%d").date() for r in rows]
        streak = 1
        for i in range(1, len(dates)):
            if dates[i] == dates[i - 1] - timedelta(days=1):
                streak += 1
            elif dates[i] == dates[i - 1]:
                # same day log - skip
                continue
            else:
                break
        return streak

    def get_total_sessions(self) -> int:
        """
        Returns the total number of study sessions logged.
        """
        return self.db.cursor.execute("SELECT COUNT(*) FROM study_log").fetchone()[0]

    def get_sessions_by_date(self, date_str: str):
        """
        Return all study sessions for a given date.
        Future expansion: attach topic info/duration if logged in detail.
        """
        return self.db.cursor.execute("SELECT date FROM study_log WHERE date=?", (date_str,)).fetchall()