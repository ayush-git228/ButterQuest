# ButterQuest: Your Ultimate Gamified Study Companion

ButterQuest transforms your study sessions with a sleek, modern UI powered by **ttkbootstrap** 
and a rich set of features designed to boost productivity, focus, and motivation.

---

## 🚀 Features at a Glance

### Dashboard  
- Modern, themed interface with a **tabbed layout** for smooth navigation.  
- Gamified header displaying your **Current Points**, **Streak**, and **Level/XP bar**.

### Subjects & Topics Management  
- Intuitive management of subjects with **color-coded tags** and deadline calendars.  
- Add/edit subjects and topics with required hours and progress tracking.  
- Checklist system to mark topic completion and visualize progress in real time.

### Study Tab  
- Powerful **study timer** with start/pause/reset controls.  
- Logs total study hours and rewards points when sessions end.  
- **Focus Mode** locks the UI except essential elements, featuring an embedded VLC video player.  
- Interactive checklist and real-time **distraction predictor** that triggers mini math puzzles to keep you sharp.  
- Engaging **gamified popups** celebrate your milestones with level-up and achievement animations.

### Schedule & Recommendations  
- Smart scheduling using backend recommendations based on deadlines, remaining hours, and completion percentage.  
- Prioritized task lists to help you plan your study sessions effectively.

### Achievements  
- Track your progress with a badge system highlighting earned achievements with detailed descriptions.  
- Enjoy visually engaging, gamified badge displays.

### Import Tools  
- Easily import topics from text or PDF files, automatically parsing required hours.  
- Seamlessly add imported topics to your selected subjects.

---

## 🎨 UI & UX Highlights  
- Cross-platform VLC integration for embedded video playback.  
- Themed calendars and notifications for a consistent, polished look.  
- Error handling ensures a smooth, crash-free experience.  
- No hard-coded IDs - select your current topic effortlessly when logging sessions.  

---

## 📥 Setup & Installation

### Prerequisites
- Python 3.8+  
- VLC media player installed on your system  
- `pip` package manager  

### Installation Steps

1. **Clone the repository**  

```bash
    git clone https://github.com/ayush-git228/ButterQuest.git
    cd butterquest
```

2. **Create and activate a virtual environment** 

```bash
    python -m venv venv
    # On Windows
    venv\Scripts\activate
    
    # On macOS/Linux
    source venv/bin/activate
```

3. **Install dependencies**

```bash
    pip install -r requirements.txt
```

4. **Run the app**

```bash
    python main.py
```