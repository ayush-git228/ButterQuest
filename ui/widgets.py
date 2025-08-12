# ui/widgets.py
import tkinter as tk
from ttkbootstrap import Frame, Label, Progressbar, Style

class XPBar(Frame):
    """
    Gamified XP/Level bar showing progress toward next level.
    Level is calculated as (points // 100) + 1.
    """
    def __init__(self, parent, current_points=0, **kwargs):
        super().__init__(parent, **kwargs)
        self.points = current_points
        self.level = 1
        self.percent = 0
        self.style = Style()

        self.level_label = Label(self, text=f"Level {self.level}", font=("Segoe UI", 11, "bold"))
        self.level_label.pack(side=tk.TOP, pady=1)

        # Removed bootstyle, using default style
        self.bar = Progressbar(self, length=150)
        self.bar.pack(side=tk.TOP, pady=1)

        self.update_xp(self.points)

    def update_xp(self, points):
        self.points = points
        self.level = max(1, self.points // 100 + 1)
        self.percent = (self.points % 100)
        self.level_label.config(text=f"Level {self.level}")
        self.bar['value'] = self.percent


class ProgressRing(tk.Canvas):
    """
    Circular progress ring to visualize percentage completion.
    """
    def __init__(self, parent, size=80, thickness=10, progress=0, color="#4caf50", **kwargs):
        super().__init__(parent, width=size, height=size, bg="white", highlightthickness=0, **kwargs)
        self.size = size
        self.thickness = thickness
        self.progress = progress
        self.color = color
        self.draw_ring()

    def draw_ring(self):
        self.delete("all")
        start = -90
        extent = (self.progress / 100) * 360
        # Background ring
        self.create_oval(
            self.thickness, self.thickness, self.size - self.thickness, self.size - self.thickness,
            outline="#ddd", width=self.thickness
        )
        # Progress arc
        self.create_arc(
            self.thickness, self.thickness, self.size - self.thickness, self.size - self.thickness,
            start=start, extent=extent, outline=self.color, width=self.thickness, style=tk.ARC
        )
        # Text percent
        self.create_text(
            self.size // 2, self.size // 2,
            text=f"{int(self.progress)}%", font=("Segoe UI", 10, "bold"),
            fill="black"
        )

    def update_progress(self, new_value):
        self.progress = max(0, min(100, new_value))
        self.draw_ring()


def achievement_popup(parent, achievement_name):
    """
    Simple popup to congratulate on achievement unlock.
    """
    win = tk.Toplevel(parent)
    win.title("Achievement Unlocked")
    # Removed bootstyle here too
    Label(win, text=f"🏆 Achievement Unlocked!\n{achievement_name}",
          font=("Segoe UI", 14, "bold")).pack(padx=20, pady=20)
    tk.Button(win, text="OK", command=win.destroy).pack(pady=10)