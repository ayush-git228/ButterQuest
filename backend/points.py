# backend/points.py
class PointsManager:
    def __init__(self, db):
        self.db = db

    def get_points(self):
        return self.db.cursor.execute("SELECT total_points FROM points").fetchone()[0]

    def add_points(self, points):
        total = self.get_points()
        self.db.cursor.execute(
            "UPDATE points SET total_points = ?",
            (total + points,)
        )
        self.db.commit()
        return total + points