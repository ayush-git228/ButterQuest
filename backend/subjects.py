# backend/subjects.py
import random
from datetime import datetime

class SubjectManager:
    def __init__(self, db):
        self.db = db

    def get_subjects(self):
        rows = self.db.cursor.execute(
            "SELECT id,name,color,deadline FROM subjects"
        ).fetchall()
        return [
            {"id": r[0], "name": r[1], "color": r[2] or "#3399ff", "deadline": r[3]}
            for r in rows
        ]

    def get_subjects_with_progress(self):
        subjects = []
        for subj in self.get_subjects():
            topics = self.db.cursor.execute(
                "SELECT hours_required, hours_studied FROM topics WHERE subject_id=?",
                (subj['id'],)
            ).fetchall()
            total_req = sum(t[0] for t in topics)
            total_studied = sum(t[1] for t in topics)
            progress = int((total_studied / total_req) * 100) if total_req else 0
            subjects.append({
                "id": subj["id"],
                "name": subj["name"],
                "color": subj["color"],
                "deadline": subj["deadline"],
                "progress": min(100, progress)
            })
        return subjects

    def add_subject(self, name):
        if name:
            colors = ["#ff6666", "#66cc66", "#6666ff", "#ffcc66", "#cc66ff", "#66cccc"]
            color = random.choice(colors)
            self.db.cursor.execute(
                "INSERT INTO subjects(name,color) VALUES (?,?)",
                (name, color)
            )
            self.db.commit()
            return True
        return False

    def edit_subject(self, old_name, new_name):
        if new_name and new_name != old_name:
            self.db.cursor.execute(
                "UPDATE subjects SET name=? WHERE name=?",
                (new_name, old_name)
            )
            self.db.commit()
            return True
        return False

    def set_deadline(self, subject_name, deadline):
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
            self.db.cursor.execute(
                "UPDATE subjects SET deadline=? WHERE name=?",
                (deadline, subject_name)
            )
            self.db.commit()
            return True
        except ValueError:
            return False