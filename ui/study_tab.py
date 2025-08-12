# ui/study_tab.py
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import vlc
import time
import random
from threading import Thread
from typing import cast
import ttkbootstrap as tb
from typing import Any, Optional
from ui.widgets import achievement_popup
from utils.distraction_monitor import DistractionMonitor


class StudyTab:
    def __init__(self, parent, db, refresh_header_callback):
        self.db = db
        self.refresh_header = refresh_header_callback
        self.frame = tb.Frame(parent)

        # State
        self.in_focus_mode = False
        self.session_running = False
        self.start_time: Optional[float] = None
        self.accumulated_seconds = 0.0
        self.elapsed_seconds = 0.0
        self.selected_topic_id = None
        self.current_subject_id = None
        self.distraction_count = 0
        self.overlay: Optional[tk.Canvas] = None
        self.overlay_opacity = 0

        # Subject selector
        top_bar = tb.Frame(self.frame)
        top_bar.pack(fill=tk.X, pady=5)

        tb.Label(top_bar, text="Subject:").pack(side=tk.LEFT, padx=5)
        self.subject_var = tk.StringVar()
        self.subject_combo = ttk.Combobox(
            top_bar, textvariable=self.subject_var, state="readonly", width=25
        )
        self.subject_combo.pack(side=tk.LEFT, padx=5)
        self.subject_combo.bind("<<ComboboxSelected>>", self.load_topics)

        tb.Label(top_bar, text="Topic:").pack(side=tk.LEFT, padx=5)
        self.topic_var = tk.StringVar()
        self.topic_combo = ttk.Combobox(
            top_bar, textvariable=self.topic_var, state="readonly", width=25
        )
        self.topic_combo.pack(side=tk.LEFT, padx=5)

        # VLC Player initialization
        self.video_instance: Any = None
        self.player: Any = None
        try:
            inst = vlc.Instance()
            mp_new = getattr(inst, "media_player_new", None)
            if callable(mp_new):
                self.video_instance = inst
                self.player = mp_new()
        except Exception:
            self.video_instance = None
            self.player = None

        self.video_frame = tk.Frame(self.frame, bg="black", height=250)
        self.video_frame.pack(fill="x", pady=5)

        tb.Button(self.frame, text="Load Video", command=self.load_video).pack(pady=5)

        # Timer
        self.timer_label = tb.Label(self.frame, text="00:00:00", font=("Segoe UI", 18, "bold"))
        self.timer_label.pack(pady=10)

        controls = tb.Frame(self.frame)
        controls.pack(pady=5)
        tb.Button(controls, text="Start Focus Mode", command=self.start_focus_mode).pack(
            side=tk.LEFT, padx=5
        )
        tb.Button(controls, text="Pause", command=self.pause_timer).pack(side=tk.LEFT, padx=5)
        tb.Button(controls, text="End Session", command=self.end_session).pack(side=tk.LEFT, padx=5)

        # Checklist — moved above refresh_subjects to fix AttributeError
        tb.Label(self.frame, text="Checklist:", font=("Segoe UI", 12, "bold")).pack(pady=5)
        self.checklist_frame = tb.Frame(self.frame)
        self.checklist_frame.pack(fill="x")
        self.check_buttons = {}

        # Distraction monitor
        self.monitor = DistractionMonitor(idle_limit_seconds=60)
        self.monitor.set_distraction_callback(self.show_recovery_game)

        # Load subjects after widgets exist
        self.refresh_subjects()

    # -------------------
    # Data loading
    # -------------------
    def refresh_subjects(self):
        subjects = self.db.subjects.get_subjects()
        names = [s["name"] for s in subjects]
        self.subject_combo["values"] = names
        if names:
            self.subject_combo.current(0)
            self.load_topics()

    def load_topics(self, event=None):
        subject_name = self.subject_var.get()
        subjects = self.db.subjects.get_subjects()
        subj = next((s for s in subjects if s["name"] == subject_name), None)
        if not subj:
            self.current_subject_id = None
            self.topic_combo["values"] = []
            self.topic_combo.set("")
            for w in self.checklist_frame.winfo_children():
                w.destroy()
            self.check_buttons = {}
            return

        self.current_subject_id = subj["id"]
        topics = self.db.topics.get_topics(subj["id"])
        names = [t[1] for t in topics]
        self.topic_combo["values"] = names
        if names:
            self.topic_combo.current(0)
            self.selected_topic_id = topics[0][0]
            self.build_checklist(topics)
        else:
            self.selected_topic_id = None
            for w in self.checklist_frame.winfo_children():
                w.destroy()
            self.check_buttons = {}

    def build_checklist(self, topics):
        for w in self.checklist_frame.winfo_children():
            w.destroy()
        self.check_buttons = {}
        for tid, name, hrs_req, hrs_studied, done in topics:
            var = tk.BooleanVar(value=bool(done))
            chk = ttk.Checkbutton(
                self.checklist_frame,
                text=f"{name} ({hrs_studied}/{hrs_req} hrs)",
                variable=var,
                command=lambda t=tid, v=var: self.toggle_checklist(t, v),
            )
            chk.pack(anchor="w")
            self.check_buttons[tid] = var

    def toggle_checklist(self, topic_id, var):
        try:
            self.db.topics.update_checklist(topic_id, var.get())
        except TypeError:
            try:
                self.db.topics.update_checklist({topic_id: var.get()})
            except Exception:
                pass
        except Exception:
            pass

    # -------------------
    # Video
    # -------------------
    def load_video(self):
        path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.mkv")])
        if not path:
            return

        if not self.video_instance or not self.player:
            try:
                inst = vlc.Instance()
                mp_new = getattr(inst, "media_player_new", None)
                if callable(mp_new):
                    self.video_instance = inst
                    self.player = mp_new()
            except Exception:
                self.video_instance = None
                self.player = None

        if not self.video_instance or not self.player:
            messagebox.showerror(
                "VLC Error",
                "VLC could not be initialized. Install python-vlc and ensure libvlc is available.",
            )
            return

        media_new = getattr(self.video_instance, "media_new", None)
        media = None
        if callable(media_new):
            try:
                media = media_new(path)
            except Exception:
                media = None

        if media is None:
            messagebox.showerror("Video Error", "Could not load selected media.")
            return

        try:
            if hasattr(self.player, "set_hwnd"):
                self.player.set_hwnd(self.video_frame.winfo_id())
            elif hasattr(self.player, "set_xwindow"):
                self.player.set_xwindow(self.video_frame.winfo_id())
            elif hasattr(self.player, "set_nsobject"):
                self.player.set_nsobject(self.video_frame.winfo_id())
        except Exception:
            pass

        try:
            set_media = getattr(self.player, "set_media", None)
            play = getattr(self.player, "play", None)
            if callable(set_media):
                set_media(media)
            if callable(play):
                play()
        except Exception:
            messagebox.showerror("Playback Error", "Unable to start playback.")

    # -------------------
    # Focus Mode Overlay
    # -------------------
    def fade_in_overlay(self, steps=10, delay=50):
        self.overlay_opacity = 0
        if not self.overlay:
            self.overlay = tk.Canvas(self.frame, bg="#000000", highlightthickness=0)
            self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

            self.frame.update_idletasks()
            w = max(1, self.frame.winfo_width())
            h = max(1, self.frame.winfo_height())

            self.overlay_text = self.overlay.create_text(
                w // 2,
                h // 2,
                text="FOCUS MODE ACTIVE\n(Only Timer, Checklist, and Video are available)",
                fill="white",
                font=("Segoe UI", 16, "bold"),
                justify="center",
            )

            try:
                if self.overlay is not None:
                    self.overlay.tkraise()  # type: ignore
                self.video_frame.tkraise()
                self.timer_label.tkraise()
                self.checklist_frame.tkraise()
            except Exception:
                pass

        self._fade_step_in(steps, delay)

    def _fade_step_in(self, steps, delay):
        if not self.overlay:
            return
        if self.overlay_opacity < steps:
            gray = 255 - int((self.overlay_opacity / steps) * 255)
            color = f"#{gray:02x}{gray:02x}{gray:02x}"
            try:
                self.overlay.config(bg=color)
            except Exception:
                pass
            self.overlay_opacity += 1
            self.frame.after(delay, lambda: self._fade_step_in(steps, delay))

    def fade_out_overlay(self, steps=10, delay=50):
        self.overlay_opacity = steps
        self._fade_step_out(steps, delay)

    def _fade_step_out(self, steps, delay):
        if not self.overlay:
            return
        if self.overlay_opacity > 0:
            gray = 255 - int((self.overlay_opacity / steps) * 255)
            color = f"#{gray:02x}{gray:02x}{gray:02x}"
            try:
                self.overlay.config(bg=color)
            except Exception:
                pass
            self.overlay_opacity -= 1
            self.frame.after(delay, lambda: self._fade_step_out(steps, delay))
        else:
            try:
                self.overlay.destroy()
            except Exception:
                pass
            self.overlay = None

    # -------------------
    # Timer & session control
    # -------------------
    def start_focus_mode(self):
        if self.session_running:
            return

        topic_name = self.topic_var.get()
        if self.current_subject_id is None:
            messagebox.showerror("Error", "Select a subject first.")
            return

        topics = self.db.topics.get_topics(self.current_subject_id)
        for t in topics:
            if t[1] == topic_name:
                self.selected_topic_id = t[0]
                break

        self.start_time = time.time()
        self.session_running = True
        self.in_focus_mode = True
        self.fade_in_overlay()
        try:
            self.monitor.start()
        except Exception:
            pass
        Thread(target=self.update_timer, daemon=True).start()

    def pause_timer(self):
        if not self.session_running:
            return
        if self.start_time:
            self.accumulated_seconds += (time.time() - self.start_time)
        self.session_running = False
        try:
            self.monitor.stop()
        except Exception:
            pass

    def update_timer(self):
        while self.session_running:
            current_run = (time.time() - self.start_time) if self.start_time else 0.0
            self.elapsed_seconds = self.accumulated_seconds + current_run
            hrs, rem = divmod(int(self.elapsed_seconds), 3600)
            mins, secs = divmod(rem, 60)
            try:
                self.timer_label.config(text=f"{hrs:02}:{mins:02}:{secs:02}")
            except tk.TclError:
                break
            time.sleep(1)

    def end_session(self):
        if not self.session_running and self.elapsed_seconds == 0:
            return

        if self.session_running:
            total_seconds = self.accumulated_seconds + (
                (time.time() - self.start_time) if self.start_time else 0.0
            )
        else:
            total_seconds = self.elapsed_seconds

        self.session_running = False
        self.in_focus_mode = False
        try:
            self.monitor.stop()
        except Exception:
            pass
        self.fade_out_overlay()

        duration_min = total_seconds / 60.0
        distraction_free = self.distraction_count == 0

        try:
            self.db.topics.update_topic_progress(
                self.selected_topic_id, round(duration_min / 60.0, 2)
            )
        except Exception:
            pass

        try:
            self.db.sessions.log_session(
                self.selected_topic_id, duration_min, distraction_free, points_earned=50
            )
        except Exception:
            pass

        if hasattr(self, "check_buttons") and self.check_buttons and all(
            v.get() for v in self.check_buttons.values()
        ):
            try:
                if self.db.achievements.unlock_achievement("Subject Master"):
                    achievement_popup(self.frame, "Subject Master")
            except Exception:
                pass

        self.accumulated_seconds = 0.0
        self.elapsed_seconds = 0.0
        self.start_time = None

        try:
            messagebox.showinfo(
                "Session Complete",
                f"Session logged!\nStreak: {self.db.sessions.get_streak_count()} days",
            )
        except Exception:
            pass

        try:
            self.refresh_header()
        except Exception:
            pass
        self.load_topics()

    # -------------------
    # Distraction Recovery
    # -------------------
    def show_recovery_game(self):
        self.distraction_count += 1
        win = tk.Toplevel(self.frame)
        win.title("Focus Recovery Challenge")

        a, b = random.randint(10, 99), random.randint(10, 99)
        tb.Label(win, text=f"What is {a} + {b}?", font=("Segoe UI", 12)).pack(pady=5)
        ans_var = tk.StringVar()
        entry = ttk.Entry(win, textvariable=ans_var)
        entry.pack(pady=5)

        def check():
            try:
                if int(ans_var.get()) == (a + b):
                    try:
                        self.db.points.add_points(20)
                    except Exception:
                        pass
                    try:
                        self.refresh_header()
                    except Exception:
                        pass
                    self.distraction_count = max(0, self.distraction_count - 1)
                    messagebox.showinfo("Good job!", "Focus restored! +20 points")
                else:
                    messagebox.showerror("Oops", "Wrong answer! Try to refocus.")
            except ValueError:
                messagebox.showerror("Error", "Please enter a number.")
            finally:
                try:
                    win.destroy()
                except Exception:
                    pass

        ttk.Button(win, text="Submit", command=check).pack(pady=5)