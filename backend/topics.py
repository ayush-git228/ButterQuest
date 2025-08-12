# backend/topics.py
class TopicManager:
    def __init__(self, db):
        self.db = db

    def get_topics(self, subject_id):
        return self.db.cursor.execute(
            "SELECT id,name,hours_required,hours_studied,done FROM topics WHERE subject_id=?",
            (subject_id,)
        ).fetchall()

    def add_topic(self, subject_id, name, hours_required):
        if name and hours_required:
            self.db.cursor.execute(
                "INSERT INTO topics(subject_id, name, hours_required) VALUES (?,?,?)",
                (subject_id, name, hours_required)
            )
            self.db.commit()
            return True
        return False

    def edit_topic(self, topic_id, new_name, new_hours):
        if new_name and new_hours:
            self.db.cursor.execute(
                "UPDATE topics SET name=?, hours_required=? WHERE id=?",
                (new_name, new_hours, topic_id)
            )
            self.db.commit()
            return True
        return False

    def update_topic_progress(self, topic_id, hours_studied):
        self.db.cursor.execute(
            "UPDATE topics SET hours_studied = hours_studied + ? WHERE id=?",
            (hours_studied, topic_id)
        )
        self.db.commit()

        req, studied = self.db.cursor.execute(
            "SELECT hours_required, hours_studied FROM topics WHERE id=?",
            (topic_id,)
        ).fetchone()
        if studied >= req:
            self.db.cursor.execute("UPDATE topics SET done=1 WHERE id=?", (topic_id,))
            self.db.commit()
            return True
        return False

    def update_checklist(self, updates):
        for tid, done in updates.items():
            self.db.cursor.execute(
                "UPDATE topics SET done=? WHERE id=?", (int(done), tid)
            )
        self.db.commit()