# ui/schedule_tab.py
import tkinter as tk
import ttkbootstrap as tb
from ttkbootstrap.tableview import Tableview
from ttkbootstrap.constants import BOTH

class ScheduleTab:
    def __init__(self, parent, db):
        self.db = db
        self.frame = tb.Frame(parent)

        tb.Label(
            self.frame,
            text="Adaptive Schedule Recommendations",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=10)

        self.table_frame = tb.Frame(self.frame)
        self.table_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # No bootstyle used here
        tb.Button(
            self.frame,
            text="Refresh",
            command=self.build_table
        ).pack(pady=5)

        self.build_table()

    def build_table(self):
        # Clear previous table
        for w in self.table_frame.winfo_children():
            w.destroy()

        topics = self.db.schedule.recommend_next_topics()

        if not topics:
            tb.Label(
                self.table_frame,
                text="No pending topics found.",
                font=("Segoe UI", 11)
            ).pack()
            return

        # Headings must match the order of data columns
        headings = [
            'Topic Name',
            'Subject Name',
            'Hours Required',
            'Hours Studied',
            'Deadline',
            'Priority Score'
        ]

        rowdata = []
        for tid, topic_name, hrs_req, hrs_studied, deadline, subj_name in topics:
            deadline_str = deadline if deadline else "No deadline"
            priority = round((hrs_req - hrs_studied) + (10 if deadline else 0), 2)
            rowdata.append((topic_name, subj_name, hrs_req, hrs_studied, deadline_str, priority))

        # Removed bootstyle here too
        tv = Tableview(
            master=self.table_frame,
            coldata=[{"text": h} for h in headings],
            rowdata=rowdata,
            paginated=False,
            searchable=False
        )
        tv.pack(fill=BOTH, expand=True)