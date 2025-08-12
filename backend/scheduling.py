# backend/scheduling.py
from datetime import datetime, timedelta

class Scheduler:
    def __init__(self, db):
        self.db = db

    def recommend_next_topics(self):
        topics = self.db.cursor.execute("""
            SELECT t.id, t.name, t.hours_required, t.hours_studied,
                   s.deadline, s.name
            FROM topics t
            JOIN subjects s ON s.id = t.subject_id
            WHERE t.done = 0
        """).fetchall()

        def urgency_score(item):
            tid, name, hrs_req, hrs_studied, deadline, subj_name = item
            remaining = hrs_req - hrs_studied
            urgency = 0
            if deadline:
                try:
                    days_left = (datetime.strptime(deadline, "%Y-%m-%d") - datetime.now()).days
                    urgency = max(0, 30 - days_left)  # Soon deadlines get higher values
                except:
                    pass
            return urgency + remaining

        sorted_topics = sorted(topics, key=urgency_score, reverse=True)
        return sorted_topics