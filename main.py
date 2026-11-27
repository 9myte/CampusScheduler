"""
Campus Event Scheduler and Conflict Detector
College Collaborative Python Project

Core Logic:
- Simple beginner-friendly Python data structures (lists, dictionaries, strings)
- CSV file storage with Venue and dependent Room Number
- Event conflict detection based on: Date, Start Time, End Time, Venue, and Room
- Standard library HTTP server for modern desktop-style dashboard UI
"""

import csv
import json
import os
import sys
import webbrowser
import subprocess
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# File path for CSV storage
CSV_FILE = "events.csv"

# Reference date for the college prototype
REFERENCE_DATE = "2026-10-05"

# Valid campus venues
VALID_VENUES = ["A Block", "B Block", "P Block", "N Block", "German Hanger"]

# Initial sample events if CSV is missing
SAMPLE_EVENTS = [
    {
        "id": "1",
        "name": "Python Workshop",
        "date": "2026-10-05",
        "start": "10:00",
        "end": "12:00",
        "venue": "A Block",
        "room": "101",
        "organizer": "Coding Club",
        "status": "Conflict"
    },
    {
        "id": "2",
        "name": "Hackathon Orientation",
        "date": "2026-10-05",
        "start": "11:00",
        "end": "13:00",
        "venue": "A Block",
        "room": "101",
        "organizer": "Tech Society",
        "status": "Conflict"
    },
    {
        "id": "3",
        "name": "Robotics Club Meeting",
        "date": "2026-10-05",
        "start": "12:30",
        "end": "14:00",
        "venue": "B Block",
        "room": "201",
        "organizer": "Robotics Club",
        "status": "Scheduled"
    },
    {
        "id": "4",
        "name": "AI Research Discussion",
        "date": "2026-10-05",
        "start": "15:00",
        "end": "16:30",
        "venue": "P Block",
        "room": "301",
        "organizer": "CS Department",
        "status": "Scheduled"
    },
    {
        "id": "5",
        "name": "Web Dev Bootcamp",
        "date": "2026-10-06",
        "start": "09:30",
        "end": "11:30",
        "venue": "B Block",
        "room": "201",
        "organizer": "Web Dev Club",
        "status": "Upcoming"
    },
    {
        "id": "6",
        "name": "Campus Hackathon 2026",
        "date": "2026-10-06",
        "start": "14:00",
        "end": "18:00",
        "venue": "German Hanger",
        "room": "",
        "organizer": "Innovation Cell",
        "status": "Upcoming"
    },
    {
        "id": "7",
        "name": "Cybersecurity Seminar",
        "date": "2026-10-07",
        "start": "10:00",
        "end": "12:00",
        "venue": "A Block",
        "room": "102",
        "organizer": "CyberSec Group",
        "status": "Upcoming"
    },
    {
        "id": "8",
        "name": "Design Thinking Workshop",
        "date": "2026-10-07",
        "start": "13:00",
        "end": "15:00",
        "venue": "N Block",
        "room": "401",
        "organizer": "Design Guild",
        "status": "Upcoming"
    },
    {
        "id": "9",
        "name": "Open Source Showcase",
        "date": "2026-10-08",
        "start": "11:00",
        "end": "13:00",
        "venue": "B Block",
        "room": "101",
        "organizer": "FOSS Club",
        "status": "Upcoming"
    },
    {
        "id": "10",
        "name": "Alumni Tech Talk",
        "date": "2026-10-09",
        "start": "16:00",
        "end": "18:00",
        "venue": "German Hanger",
        "room": "",
        "organizer": "Alumni Relations",
        "status": "Upcoming"
    },
    {
        "id": "11",
        "name": "Competitive Coding Contest",
        "date": "2026-10-10",
        "start": "14:00",
        "end": "17:00",
        "venue": "P Block",
        "room": "101",
        "organizer": "ACM Chapter",
        "status": "Upcoming"
    },
    {
        "id": "12",
        "name": "Faculty Coordination Meet",
        "date": "2026-10-04",
        "start": "09:00",
        "end": "10:00",
        "venue": "N Block",
        "room": "101",
        "organizer": "Academic Office",
        "status": "Completed"
    }
]


# ==============================================================================
# SECTION 1: CORE FUNCTIONS (EASY TO EXPLAIN IN VIVA)
# ==============================================================================

def format_location(venue, room=""):
    """
    Returns complete location string:
    'A Block · Room 101' or 'German Hanger' (no room suffix).
    """
    v = (venue or "").strip()
    r = (room or "").strip()
    if v.lower() == "german hanger" or not r:
        return v if v else "German Hanger"
    return f"{v} · Room {r}"


def load_events(filename=CSV_FILE):
    """
    Reads events from the CSV file and returns a list of dictionaries.
    If the file does not exist, it initializes it with sample events.
    """
    events = []
    if not os.path.exists(filename):
        save_events(SAMPLE_EVENTS, filename)
        return list(SAMPLE_EVENTS)

    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            item = dict(row)
            if "room" not in item:
                item["room"] = ""
            events.append(item)
    return events


def save_events(events, filename=CSV_FILE):
    """
    Writes the list of event dictionaries back into the CSV file.
    """
    fieldnames = ["id", "name", "date", "start", "end", "venue", "room", "organizer", "status"]
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for event in events:
            writer.writerow({
                "id": str(event.get("id", "")),
                "name": str(event.get("name", "")),
                "date": str(event.get("date", "")),
                "start": str(event.get("start", "")),
                "end": str(event.get("end", "")),
                "venue": str(event.get("venue", "")),
                "room": str(event.get("room", "")),
                "organizer": str(event.get("organizer", "Campus Club")),
                "status": str(event.get("status", "Scheduled"))
            })


def check_conflict(new_event, events, ignore_id=None):
    """
    Checks if new_event conflicts with any existing event.
    Two events conflict if:
    1. Same date: event["date"] == new_event["date"]
    2. Same location:
       - If German Hanger: same place.
       - If a Block: event["room"] == new_event["room"]
    3. Overlapping time: new_start < existing_end and new_end > existing_start
    """
    new_venue = new_event.get("venue", "").strip()
    new_room = new_event.get("room", "").strip()
    new_date = new_event.get("date", "").strip()
    new_start = new_event.get("start", "").strip()
    new_end = new_event.get("end", "").strip()

    for event in events:
        if ignore_id and str(event.get("id")) == str(ignore_id):
            continue

        if event["date"] == new_date:
            if event["venue"].strip().lower() == new_venue.lower():
                if new_venue.lower() == "german hanger":
                    same_place = True
                else:
                    same_place = (event.get("room", "").strip().lower() == new_room.lower())

                if same_place:
                    # Overlap formula: start1 < end2 and end1 > start2
                    if new_start < event["end"] and new_end > event["start"]:
                        return event

    return None


def validate_event_input(event_name, event_date, start_time, end_time, venue, room=""):
    """
    Validates required fields, venue constraints, and time order.
    Returns an error message string if invalid, or None if valid.
    """
    if not event_name or not event_name.strip():
        return "Event name cannot be empty."
    if not event_date or not event_date.strip():
        return "Event date is required."
    if not start_time or not start_time.strip():
        return "Start time is required."
    if not end_time or not end_time.strip():
        return "End time is required."
    if not venue or not venue.strip():
        return "Venue is required."

    v_clean = venue.strip()
    if v_clean not in VALID_VENUES:
        return f"Invalid venue '{v_clean}'. Allowed: {', '.join(VALID_VENUES)}."

    if v_clean != "German Hanger":
        if not room or not str(room).strip():
            return f"Room number is required for {v_clean}."

    if end_time <= start_time:
        return "End time must be later than start time."
    return None


def add_event(event_name, event_date, start_time, end_time, venue, room="", organizer="Campus Club"):
    """
    Validates input, checks for conflicts, adds the new event, and saves to CSV.
    """
    validation_error = validate_event_input(event_name, event_date, start_time, end_time, venue, room)
    if validation_error:
        return False, validation_error, None

    events = load_events()
    room_clean = "" if venue.strip().lower() == "german hanger" else room.strip()

    new_event = {
        "name": event_name.strip(),
        "date": event_date.strip(),
        "start": start_time.strip(),
        "end": end_time.strip(),
        "venue": venue.strip(),
        "room": room_clean,
        "organizer": organizer.strip() if organizer else "Campus Club"
    }

    # Check for conflict
    conflicting_event = check_conflict(new_event, events)

    # Determine status
    if conflicting_event:
        new_event["status"] = "Conflict"
    elif new_event["date"] > REFERENCE_DATE:
        new_event["status"] = "Upcoming"
    elif new_event["date"] == REFERENCE_DATE:
        new_event["status"] = "Scheduled"
    else:
        new_event["status"] = "Completed"

    # Generate a simple numeric ID
    max_id = 0
    for e in events:
        try:
            val = int(e.get("id", 0))
            if val > max_id:
                max_id = val
        except ValueError:
            pass
    new_event["id"] = str(max_id + 1)

    events.append(new_event)
    save_events(events)

    if conflicting_event:
        loc = format_location(conflicting_event["venue"], conflicting_event.get("room", ""))
        return True, f"Event added with conflict warning: Overlaps with '{conflicting_event['name']}' in {loc}.", new_event
    return True, f"Event added successfully in {format_location(new_event['venue'], new_event['room'])}!", new_event


def update_event(event_id, event_name, event_date, start_time, end_time, venue, room="", organizer="Campus Club"):
    """
    Updates an existing event and refreshes CSV storage.
    """
    validation_error = validate_event_input(event_name, event_date, start_time, end_time, venue, room)
    if validation_error:
        return False, validation_error

    events = load_events()
    target_index = -1
    for index, e in enumerate(events):
        if str(e.get("id")) == str(event_id):
            target_index = index
            break

    if target_index == -1:
        return False, "Event not found."

    room_clean = "" if venue.strip().lower() == "german hanger" else room.strip()

    updated = {
        "id": str(event_id),
        "name": event_name.strip(),
        "date": event_date.strip(),
        "start": start_time.strip(),
        "end": end_time.strip(),
        "venue": venue.strip(),
        "room": room_clean,
        "organizer": organizer.strip() if organizer else "Campus Club"
    }

    conflict = check_conflict(updated, events, ignore_id=event_id)
    if conflict:
        updated["status"] = "Conflict"
    elif updated["date"] > REFERENCE_DATE:
        updated["status"] = "Upcoming"
    elif updated["date"] == REFERENCE_DATE:
        updated["status"] = "Scheduled"
    else:
        updated["status"] = "Completed"

    events[target_index] = updated
    save_events(events)
    return True, "Event updated successfully!"


def delete_event(event_id):
    """
    Deletes an event by ID from the events list and updates CSV storage.
    """
    events = load_events()
    new_events = [e for e in events if str(e.get("id")) != str(event_id)]
    if len(new_events) == len(events):
        return False, "Event ID not found."
    save_events(new_events)
    return True, "Event deleted successfully."


def search_events(events, keyword="", venue="", room="", date="", organizer=""):
    """
    Filters events by search keyword, venue, room, date, and organizer.
    """
    filtered = []
    keyword = keyword.strip().lower()
    venue = venue.strip().lower()
    room = room.strip().lower()
    date = date.strip()
    organizer = organizer.strip().lower()

    for e in events:
        match_keyword = True
        if keyword:
            match_keyword = (keyword in e["name"].lower()) or (keyword in e["organizer"].lower())

        match_venue = True
        if venue:
            match_venue = (e["venue"].lower() == venue)

        match_room = True
        if room:
            match_room = (e.get("room", "").lower() == room)

        match_date = True
        if date:
            match_date = (e["date"] == date)

        match_organizer = True
        if organizer:
            match_organizer = (organizer in e["organizer"].lower())

        if match_keyword and match_venue and match_room and match_date and match_organizer:
            filtered.append(e)

    return filtered


def find_all_conflicts(events):
    """
    Finds all pairs of events in the schedule that overlap in the same venue and room.
    """
    conflicts = []
    n = len(events)
    for i in range(n):
        for j in range(i + 1, n):
            e1 = events[i]
            e2 = events[j]
            if e1["date"] == e2["date"]:
                if e1["venue"].strip().lower() == e2["venue"].strip().lower():
                    if e1["venue"].strip().lower() == "german hanger":
                        same_place = True
                    else:
                        same_place = (e1.get("room", "").strip().lower() == e2.get("room", "").strip().lower())

                    if same_place:
                        if e1["start"] < e2["end"] and e1["end"] > e2["start"]:
                            overlap_start = max(e1["start"], e2["start"])
                            overlap_end = min(e1["end"], e2["end"])
                            loc = format_location(e1["venue"], e1.get("room", ""))
                            conflicts.append({
                                "event1": e1,
                                "event2": e2,
                                "venue": e1["venue"],
                                "room": e1.get("room", ""),
                                "location": loc,
                                "date": e1["date"],
                                "overlap_time": f"{overlap_start} – {overlap_end}",
                                "suggestion": f"Move '{e2['name']}' to another room or reschedule after {e1['end']}."
                            })
    return conflicts


def get_statistics(events, ref_date=REFERENCE_DATE):
    """
    Calculates summary metrics: Total, Today, Upcoming, Conflicts.
    """
    total = len(events)
    today = 0
    upcoming = 0

    conflicting_ids = set()
    conflicts_list = find_all_conflicts(events)
    for pair in conflicts_list:
        conflicting_ids.add(str(pair["event1"].get("id")))
        conflicting_ids.add(str(pair["event2"].get("id")))

    for e in events:
        if e["date"] == ref_date:
            today += 1
        elif e["date"] > ref_date:
            upcoming += 1

    return {
        "total": total,
        "today": today,
        "upcoming": upcoming,
        "conflicts": len(conflicting_ids)
    }


def display_events(events):
    """
    Helper function to print events in a clean text table in terminal (for viva demo).
    """
    print("-" * 88)
    print(f"{'ID':<4} {'Event Name':<24} {'Date':<12} {'Time':<14} {'Location':<22} {'Status':<10}")
    print("-" * 88)
    for e in events:
        time_str = f"{e['start']}-{e['end']}"
        loc_str = format_location(e.get("venue", ""), e.get("room", ""))
        print(f"{e.get('id',''):<4} {e['name'][:22]:<24} {e['date']:<12} {time_str:<14} {loc_str[:20]:<22} {e.get('status',''):<10}")
    print("-" * 88)


# ==============================================================================
# SECTION 2: LIGHTWEIGHT STANDARD LIBRARY HTTP SERVER FOR MODERN UI
# ==============================================================================

class SchedulerHandler(SimpleHTTPRequestHandler):
    """
    Simple built-in HTTP server handler to serve the SaaS dashboard
    and process conflict detection and event management actions.
    """

    def send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/events":
            events = load_events()
            conflicts_list = find_all_conflicts(events)
            conflict_ids = set()
            for pair in conflicts_list:
                conflict_ids.add(str(pair["event1"].get("id")))
                conflict_ids.add(str(pair["event2"].get("id")))

            for e in events:
                if str(e.get("id")) in conflict_ids:
                    e["status"] = "Conflict"
                elif e["date"] > REFERENCE_DATE:
                    e["status"] = "Upcoming"
                elif e["date"] == REFERENCE_DATE:
                    e["status"] = "Scheduled"
                else:
                    e["status"] = "Completed"

            self.send_json(200, {"success": True, "events": events})
            return

        elif path == "/api/stats":
            events = load_events()
            stats = get_statistics(events)
            self.send_json(200, {"success": True, "stats": stats})
            return

        elif path == "/api/conflicts":
            events = load_events()
            conflicts = find_all_conflicts(events)
            self.send_json(200, {"success": True, "conflicts": conflicts})
            return

        # Default: Serve HTML / static files
        if path == "/" or path == "":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)
        payload = {}
        if post_data:
            try:
                payload = json.loads(post_data.decode("utf-8"))
            except Exception:
                payload = {}

        if path == "/api/check-conflict":
            event_name = payload.get("name", "").strip()
            event_date = payload.get("date", "").strip()
            start_time = payload.get("start", "").strip()
            end_time = payload.get("end", "").strip()
            venue = payload.get("venue", "").strip()
            room = payload.get("room", "").strip()
            ignore_id = payload.get("ignore_id")

            validation_error = validate_event_input(event_name, event_date, start_time, end_time, venue, room)
            if validation_error:
                self.send_json(400, {"success": False, "error": validation_error})
                return

            new_event = {
                "name": event_name,
                "date": event_date,
                "start": start_time,
                "end": end_time,
                "venue": venue,
                "room": "" if venue.lower() == "german hanger" else room
            }

            events = load_events()
            conflicting_event = check_conflict(new_event, events, ignore_id=ignore_id)

            if conflicting_event:
                conf_loc = format_location(conflicting_event["venue"], conflicting_event.get("room", ""))
                req_loc = format_location(new_event["venue"], new_event["room"])
                self.send_json(200, {
                    "success": True,
                    "has_conflict": True,
                    "conflicting_event": conflicting_event,
                    "message": f"'{conflicting_event['name']}' overlaps with '{new_event['name']}' in {conf_loc}.",
                    "details": {
                        "venue": conflicting_event["venue"],
                        "room": conflicting_event.get("room", ""),
                        "location": conf_loc,
                        "existing_time": f"{conflicting_event['start']} – {conflicting_event['end']}",
                        "requested_time": f"{new_event['start']} – {new_event['end']}"
                    }
                })
            else:
                self.send_json(200, {
                    "success": True,
                    "has_conflict": False,
                    "message": f"Your event can be scheduled at this time in {format_location(new_event['venue'], new_event['room'])}."
                })
            return

        elif path == "/api/add-event":
            success, msg, new_event = add_event(
                event_name=payload.get("name"),
                event_date=payload.get("date"),
                start_time=payload.get("start"),
                end_time=payload.get("end"),
                venue=payload.get("venue"),
                room=payload.get("room", ""),
                organizer=payload.get("organizer", "Campus Club")
            )
            if success:
                self.send_json(200, {"success": True, "message": msg, "event": new_event})
            else:
                self.send_json(400, {"success": False, "error": msg})
            return

        elif path == "/api/update-event":
            event_id = payload.get("id")
            success, msg = update_event(
                event_id=event_id,
                event_name=payload.get("name"),
                event_date=payload.get("date"),
                start_time=payload.get("start"),
                end_time=payload.get("end"),
                venue=payload.get("venue"),
                room=payload.get("room", ""),
                organizer=payload.get("organizer", "Campus Club")
            )
            if success:
                self.send_json(200, {"success": True, "message": msg})
            else:
                self.send_json(400, {"success": False, "error": msg})
            return

        elif path == "/api/delete-event":
            event_id = payload.get("id")
            success, msg = delete_event(event_id)
            if success:
                self.send_json(200, {"success": True, "message": msg})
            else:
                self.send_json(400, {"success": False, "error": msg})
            return

        elif path == "/api/reset-sample":
            save_events(SAMPLE_EVENTS)
            self.send_json(200, {"success": True, "message": "Reset to 12 sample campus events successfully."})
            return

        self.send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        return


# ==============================================================================
# SECTION 3: APPLICATION LAUNCHER
# ==============================================================================

def run_desktop_ui(port=5000):
    """
    Starts local server and opens app in standalone window mode (Edge) or default browser.
    """
    server_address = ("", port)
    try:
        httpd = HTTPServer(server_address, SchedulerHandler)
    except OSError:
        port = 5001
        server_address = ("", port)
        httpd = HTTPServer(server_address, SchedulerHandler)

    app_url = f"http://localhost:{port}"

    print("=" * 65)
    print("   CAMPUS EVENT SCHEDULER & CONFLICT DETECTOR")
    print("   College Collaborative Project (Milestone 1)")
    print("=" * 65)
    print(f"[*] Dashboard running at: {app_url}")
    print("[*] Storage: events.csv")
    print("[*] Press Ctrl+C in terminal to stop server")
    print("=" * 65)

    edge_paths = [
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    ]
    opened = False
    for edge in edge_paths:
        if os.path.exists(edge):
            try:
                subprocess.Popen([edge, f"--app={app_url}"])
                opened = True
                break
            except Exception:
                pass

    if not opened:
        webbrowser.open(app_url)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Scheduler server stopped cleanly.")
        httpd.server_close()


def run_cli_menu():
    """
    Interactive Terminal Menu for viva presentation (demonstrating pure Python).
    """
    events = load_events()
    while True:
        print("\n--- CAMPUS EVENT SCHEDULER (CLI MODE) ---")
        print("1. Display All Events")
        print("2. Check Event Conflict")
        print("3. Add New Event")
        print("4. Find All Existing Conflicts")
        print("5. Search & Filter Events")
        print("6. Reset to Sample Data")
        print("7. Exit")

        choice = input("Enter choice (1-7): ").strip()
        if choice == "1":
            events = load_events()
            display_events(events)

        elif choice == "2":
            print("\nEnter event details to test conflict:")
            name = input("Event Name: ").strip()
            date = input("Date (YYYY-MM-DD, e.g. 2026-10-05): ").strip()
            start = input("Start Time (HH:MM, e.g. 10:30): ").strip()
            end = input("End Time (HH:MM, e.g. 12:00): ").strip()
            print(f"Available Venues: {', '.join(VALID_VENUES)}")
            venue = input("Venue: ").strip()
            room = ""
            if venue.lower() != "german hanger":
                room = input("Room Number (e.g. 101, 102, 201): ").strip()

            new_ev = {"name": name, "date": date, "start": start, "end": end, "venue": venue, "room": room}
            conflict = check_conflict(new_ev, events)
            if conflict:
                print("\n[!] CONFLICT DETECTED!")
                print(f"Overlaps with: {conflict['name']}")
                print(f"Location: {format_location(conflict['venue'], conflict.get('room',''))}")
                print(f"Existing Time: {conflict['start']} - {conflict['end']}")
            else:
                print(f"\n[+] NO CONFLICT DETECTED. {format_location(venue, room)} is free!")

        elif choice == "3":
            name = input("Event Name: ").strip()
            date = input("Date (YYYY-MM-DD): ").strip()
            start = input("Start Time (HH:MM): ").strip()
            end = input("End Time (HH:MM): ").strip()
            print(f"Available Venues: {', '.join(VALID_VENUES)}")
            venue = input("Venue: ").strip()
            room = ""
            if venue.lower() != "german hanger":
                room = input("Room Number (e.g. 101): ").strip()
            organizer = input("Organizer: ").strip()

            success, msg, _ = add_event(name, date, start, end, venue, room, organizer)
            print(f"\nResult: {msg}")
            events = load_events()

        elif choice == "4":
            conflicts = find_all_conflicts(events)
            if not conflicts:
                print("\nNo conflicts found in the schedule.")
            else:
                print(f"\nFound {len(conflicts)} conflict(s):")
                for c in conflicts:
                    print(f"- {c['event1']['name']} & {c['event2']['name']} at {c['location']} on {c['date']} ({c['overlap_time']})")

        elif choice == "5":
            keyword = input("Search keyword (or Enter to skip): ").strip()
            venue = input("Filter by Venue (or Enter to skip): ").strip()
            room = input("Filter by Room Number (or Enter to skip): ").strip()
            date = input("Filter by Date (YYYY-MM-DD or Enter): ").strip()
            results = search_events(events, keyword=keyword, venue=venue, room=room, date=date)
            print(f"\nFound {len(results)} matching event(s):")
            display_events(results)

        elif choice == "6":
            save_events(SAMPLE_EVENTS)
            events = load_events()
            print("\nReset to 12 sample events.")

        elif choice == "7":
            print("Exiting CLI. Goodbye!")
            break


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].lower() == "--cli":
        run_cli_menu()
    else:
        run_desktop_ui()
