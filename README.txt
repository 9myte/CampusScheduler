================================================================================
CAMPUS EVENT SCHEDULER AND CONFLICT DETECTOR
College Collaborative Python Project — Milestone 1 Prototype
================================================================================

1. PROJECT OVERVIEW
-------------------
The Campus Event Scheduler and Conflict Detector is a modern desktop-style
application designed to help college departments, clubs, and campus administrators
schedule events without venue collisions.

The system solves the core computational scheduling problem:
"Can an event be booked in a given campus venue/room without overlapping with existing events?"

Key Features:
- Real-time Conflict Detection (Date, Venue, Room Number, Start Time, End Time)
- Complete Campus Location Support:
  * Academic Blocks: A Block, B Block, P Block, N Block (with Room Numbers e.g. 101, 102, 201)
  * Open Venues: German Hanger (no room number required)
- Modern SaaS Dashboard UI (Clean Dark/Light neutral theme, Indigo accent)
- Statistics Overview (Total Events, Today's Events, Upcoming, Active Conflicts)
- Interactive Schedule Timeline (Vertical time axis with visual conflict indicators)
- Search & Filterable Event Directory
- Simple CSV Data Storage (events.csv)
- Dual Execution Mode: Modern Desktop App or Terminal CLI (for Viva presentation)


2. FILE STRUCTURE
-----------------
pyproj/
│
├── run.bat         --> One-click Windows desktop launcher (double-click to start).
│
├── main.py        --> Pure beginner-friendly Python core logic, CSV operations,
│                      conflict detection algorithm, and lightweight local server.
│
├── index.html     --> Modern SaaS desktop interface (HTML5, CSS3, Vanilla JS,
│                      custom SVG icons, modals, and toast notifications).
│                      Supports both connected Python mode and browser mode!
│
├── events.csv     --> Persistent database of 12 sample campus events.
│
└── README.txt     --> Project documentation and Viva examination guide.


3. HOW TO RUN THE PROJECT
-------------------------

Method A: 1-Click Windows Launcher (Easiest)
--------------------------------------------
Simply double-click `run.bat` in this folder.
This automatically starts the Python server and opens the desktop dashboard.


Method B: Command Line (Desktop Dashboard)
------------------------------------------
Open terminal / command prompt in this directory and run:

    python main.py

What happens:
1. Python starts the lightweight local server on http://localhost:5000
2. Automatically launches the modern dashboard UI in standalone desktop mode
3. Real-time sync with `events.csv` is active.


Method C: Direct Browser Opening (Zero-Install)
-----------------------------------------------
You can also directly double-click `index.html` to open it in Chrome, Edge,
or any browser. The built-in client engine runs full conflict detection,
saves events in browser storage, and allows exporting updated `events.csv`.


Method D: Pure Console / CLI Mode (For Viva Examination)
--------------------------------------------------------
If your professor asks to demonstrate pure Python in the terminal without a browser:

    python main.py --cli

This provides an interactive terminal menu:
1. Display All Events in an ASCII table
2. Check Event Conflict interactively
3. Add New Event
4. Find All Existing Conflicts
5. Search & Filter Events
6. Reset to Sample Events
7. Exit


4. CONFLICT DETECTION LOGIC (HOW IT WORKS)
------------------------------------------
The algorithm compares a candidate event with all existing events in `events.csv`.

Two events conflict if and only if all four conditions are met:
1. Same Date:
   event["date"] == new_event["date"]

2. Same Venue & Room (Complete Location):
   if event["venue"] == new_event["venue"]:
       if event["venue"] == "German Hanger":
           same_place = True  # German Hanger is a single open hall (no rooms)
       else:
           same_place = (event["room"] == new_event["room"])

   Important Rule:
   - A Block · Room 101 and A Block · Room 102 at the same time is NOT a conflict
     because they are in different rooms.
   - A Block · Room 101 and A Block · Room 101 at overlapping times IS a conflict.
   - German Hanger and German Hanger at overlapping times IS a conflict.

3. Overlapping Time Intervals:
   new_start < existing_end and new_end > existing_start

Why this formula works:
Two time intervals [A, B] and [C, D] do NOT overlap if B <= C (first ends before
second starts) or D <= A (second ends before first starts).
By De Morgan's Law, negating this condition gives:
Overlap = (new_start < existing_end) and (new_end > existing_start)

This single condition correctly detects:
- Partial overlaps (e.g., 10:00–12:00 vs 11:00–13:00)
- Complete containment (e.g., 10:00–14:00 vs 11:00–12:00)
- Identical time slots (e.g., 10:00–12:00 vs 10:00–12:00)


5. VIVA EXAMINATION QUESTIONS & ANSWERS
---------------------------------------

Q1: What Python data structures did you use?
A:  "We used a list of dictionaries. Each event is represented as a dictionary
    with keys: id, name, date, start, end, venue, room, organizer, and status.
    The entire schedule is stored as a list of these dictionaries."

Q2: How does the system handle room numbers and German Hanger?
A:  "Campus venues are classified into academic blocks (A Block, B Block,
    P Block, N Block) and open venues (German Hanger). For academic blocks,
    room numbers are required and verified so events in different rooms do not
    trigger false conflicts. For German Hanger, room numbers are not applicable
    and left blank; any overlapping booking in the Hanger is flagged as a conflict."

Q3: Why did you store times in "HH:MM" 24-hour format?
A:  "In 24-hour HH:MM format, lexicographical string comparison is identical to
    chronological time comparison. For example, '10:00' < '12:00' is True.
    This allows simple, fast comparisons without needing external libraries."

Q4: What is the time complexity of your conflict checker?
A:  "Checking a single new event against N existing events is O(N) linear time,
    as it inspects each event once in a single for-loop. Detecting all conflicts
    across all events in the schedule is O(N^2) using pairwise comparison."

Q5: How does the application store data?
A:  "We use CSV storage via Python's built-in `csv.DictReader` and
    `csv.DictWriter`. It is lightweight, requires no external database setup,
    and can be easily edited or backed up."

Q6: How does the Python backend communicate with the modern frontend?
A:  "We used Python's built-in `http.server` module from the standard library.
    No heavy frameworks like Flask or Django were needed. When the frontend
    sends a request (e.g. Check Availability), Python processes the data using
    the `check_conflict()` function and returns the result."


6. SAMPLE DATASET (12 EVENTS)
-----------------------------
1.  Python Workshop          | 2026-10-05 | 10:00–12:00 | A Block · Room 101  [Conflict]
2.  Hackathon Orientation    | 2026-10-05 | 11:00–13:00 | A Block · Room 101  [Conflict]
3.  Robotics Club Meeting    | 2026-10-05 | 12:30–14:00 | B Block · Room 201  [Scheduled]
4.  AI Research Discussion   | 2026-10-05 | 15:00–16:30 | P Block · Room 301  [Scheduled]
5.  Web Dev Bootcamp         | 2026-10-06 | 09:30–11:30 | B Block · Room 201  [Upcoming]
6.  Campus Hackathon 2026    | 2026-10-06 | 14:00–18:00 | German Hanger       [Upcoming]
7.  Cybersecurity Seminar    | 2026-10-07 | 10:00–12:00 | A Block · Room 102  [Upcoming]
8.  Design Thinking Workshop | 2026-10-07 | 13:00–15:00 | N Block · Room 401  [Upcoming]
9.  Open Source Showcase     | 2026-10-08 | 11:00–13:00 | B Block · Room 101  [Upcoming]
10. Alumni Tech Talk         | 2026-10-09 | 16:00–18:00 | German Hanger       [Upcoming]
11. Competitive Coding       | 2026-10-10 | 14:00–17:00 | P Block · Room 101  [Upcoming]
12. Faculty Coordination     | 2026-10-04 | 09:00–10:00 | N Block · Room 101  [Completed]

================================================================================
