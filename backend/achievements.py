# backend/achievements.py
class AchievementManager:
    def __init__(self, db):
        self.db = db

    def get_achievements(self):
        return self.db.cursor.execute(
            "SELECT id,name,description,earned FROM achievements"
        ).fetchall()

    def unlock_achievement(self, name):
        row = self.db.cursor.execute(
            "SELECT earned FROM achievements WHERE name=?",
            (name,)
        ).fetchone()
        if row and row[0] == 1:
            return False
        self.db.cursor.execute(
            "UPDATE achievements SET earned=1 WHERE name=?",
            (name,)
        )
        self.db.commit()
        return True