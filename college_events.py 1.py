"""
College Event Manager & Reminder System
Course: Computational Thinking and Programming (2026CSAE100)

Team:
    Suryanshu Singh   S26CSEU0187
    Anurag Chahhar    S26CSEU0223
    Aryan Chaudhary   S26CSEU0173
    Ryan Sehrawat     S26CSEU0181
    Sohan Pandab      S26CSEU0190

Run:   python college_events.py
Test:  python college_events.py --test

Data is stored in events.csv and registrations.csv (created automatically
with sample events on first run).
"""

import csv
import os
import sys
from datetime import datetime, date, timedelta

EVENT_FILE = "events.csv"
REG_FILE = "registrations.csv"
REPORT_FILE = "event_report.txt"

EVENT_FIELDS = ["id", "title", "category", "date", "start", "end",
                "venue", "organizer", "capacity"]
REG_FIELDS = ["event_id", "roll_no", "name"]
CATEGORIES = ["Technical", "Cultural", "Sports", "Workshop", "Academic", "Social"]


# =====================================================================
# MODULE 1: FILE HANDLING (load / save data)
# =====================================================================

def seed_sample_events():
    """Create sample events relative to today so reminders can be demoed."""
    today = date.today()
    sample = [
        # title, category, day offset, start, end, venue, organizer, capacity
        ("Hackathon 2026", "Technical", 0, "10:00", "18:00", "Main Auditorium", "Coding Club", 100),
        ("Annual Cultural Night", "Cultural", 1, "17:00", "21:00", "Open Air Theatre", "Cultural Committee", 300),
        ("Python Workshop", "Workshop", 2, "14:00", "16:00", "Lab 3", "CS Department", 40),
        ("Inter-Branch Cricket", "Sports", 4, "09:00", "13:00", "Sports Ground", "Sports Council", 60),
        ("Guest Lecture: AI in Industry", "Academic", 6, "11:00", "12:30", "Seminar Hall", "Dean Office", 150),
        ("Freshers Meet", "Social", 10, "16:00", "19:00", "Main Auditorium", "Student Council", 250),
        ("Robotics Showcase", "Technical", 15, "10:00", "15:00", "Lab 3", "Robotics Club", 50),
    ]
    events = []
    for i, (title, cat, off, st, en, venue, org, cap) in enumerate(sample, start=1):
        d = (today + timedelta(days=off)).strftime("%d-%m-%Y")
        events.append({"id": str(i), "title": title, "category": cat, "date": d,
                       "start": st, "end": en, "venue": venue,
                       "organizer": org, "capacity": str(cap)})
    save_events(events)
    return events


def load_events():
    if not os.path.exists(EVENT_FILE):
        return seed_sample_events()
    events = []
    try:
        with open(EVENT_FILE, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                events.append(row)
    except (OSError, csv.Error) as err:
        print(f"Could not read {EVENT_FILE}: {err}")
    return events


def save_events(events):
    try:
        with open(EVENT_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=EVENT_FIELDS)
            writer.writeheader()
            writer.writerows(events)
    except OSError as err:
        print(f"Could not save events: {err}")


def load_regs():
    regs = []
    if os.path.exists(REG_FILE):
        try:
            with open(REG_FILE, newline="", encoding="utf-8") as f:
                regs = list(csv.DictReader(f))
        except (OSError, csv.Error) as err:
            print(f"Could not read {REG_FILE}: {err}")
    return regs


def save_regs(regs):
    try:
        with open(REG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REG_FIELDS)
            writer.writeheader()
            writer.writerows(regs)
    except OSError as err:
        print(f"Could not save registrations: {err}")


# =====================================================================
# MODULE 2: INPUT VALIDATION HELPERS
# =====================================================================

def parse_date(text):
    """Return a date object for 'DD-MM-YYYY', or None if invalid."""
    try:
        return datetime.strptime(text.strip(), "%d-%m-%Y").date()
    except ValueError:
        return None


def parse_time(text):
    """Return a datetime for 'HH:MM' (24-hour), or None if invalid."""
    try:
        return datetime.strptime(text.strip(), "%H:%M")
    except ValueError:
        return None


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  Input cannot be empty.")


def ask_int(prompt, low, high):
    while True:
        value = input(prompt).strip()
        if value.isdigit() and low <= int(value) <= high:
            return int(value)
        print(f"  Enter a whole number between {low} and {high}.")


def ask_date(prompt):
    while True:
        d = parse_date(input(prompt))
        if d:
            return d
        print("  Invalid date. Use DD-MM-YYYY (e.g. 25-12-2026).")


def ask_time(prompt):
    while True:
        value = input(prompt).strip()
        if parse_time(value):
            return value
        print("  Invalid time. Use 24-hour HH:MM (e.g. 14:30).")


def ask_category():
    print("  Categories:")
    for i, c in enumerate(CATEGORIES, start=1):
        print(f"   {i}. {c}")
    return CATEGORIES[ask_int("  Choose category number: ", 1, len(CATEGORIES)) - 1]


def ask_roll_no():
    while True:
        roll = input("Roll number (e.g. S26CSEU0187): ").strip().upper()
        if roll.isalnum() and len(roll) >= 6:
            return roll
        print("  Invalid roll number.")


# =====================================================================
# MODULE 3: EVENT MANAGEMENT (add / view / edit / delete)
# =====================================================================

def next_id(events):
    return str(max((int(e["id"]) for e in events), default=0) + 1)


def find_event(events, event_id):
    for e in events:
        if e["id"] == event_id:
            return e
    return None


def event_date(ev):
    return parse_date(ev["date"])


def sort_events(events):
    """Sort by date, then start time. Events with bad dates go last."""
    def key(e):
        d = event_date(e) or date.max
        t = parse_time(e["start"]) or datetime.max
        return (d, t)
    return sorted(events, key=key)


def print_events(events, regs=None):
    if not events:
        print("  No events to show.")
        return
    print(f"\n{'ID':<4}{'Title':<32}{'Category':<11}{'Date':<12}"
          f"{'Time':<13}{'Venue':<18}{'Seats'}")
    print("-" * 100)
    for e in sort_events(events):
        left = seats_left(e, regs) if regs is not None else e["capacity"]
        print(f"{e['id']:<4}{e['title'][:30]:<32}{e['category']:<11}{e['date']:<12}"
              f"{e['start'] + '-' + e['end']:<13}{e['venue'][:16]:<18}{left}")


def add_event(events):
    print("\n--- Add New Event ---")
    title = ask_text("Title: ")
    category = ask_category()
    d = ask_date("Date (DD-MM-YYYY): ")
    while True:
        start = ask_time("Start time (HH:MM): ")
        end = ask_time("End time (HH:MM): ")
        if parse_time(end) > parse_time(start):
            break
        print("  End time must be after start time.")
    venue = ask_text("Venue: ")
    organizer = ask_text("Organizer: ")
    capacity = ask_int("Capacity (1-10000): ", 1, 10000)

    new_ev = {"id": next_id(events), "title": title, "category": category,
              "date": d.strftime("%d-%m-%Y"), "start": start, "end": end,
              "venue": venue, "organizer": organizer, "capacity": str(capacity)}

    clashes = find_conflicts(events, new_ev)
    if clashes:
        print("\n  WARNING: This event clashes with:")
        for c in clashes:
            print(f"   - {c['title']} ({c['start']}-{c['end']}) at {c['venue']}")
        if input("  Add anyway? (y/n): ").strip().lower() != "y":
            print("  Event not added.")
            return
    events.append(new_ev)
    save_events(events)
    print("  Event added successfully.")


def edit_event(events):
    print("\n--- Edit Event ---")
    ev = find_event(events, input("Enter event ID: ").strip())
    if not ev:
        print("  Event not found.")
        return
    fields = ["title", "date", "start", "end", "venue", "organizer", "capacity"]
    for i, f in enumerate(fields, start=1):
        print(f"  {i}. {f} (current: {ev[f]})")
    choice = ask_int("Field to change: ", 1, len(fields))
    field = fields[choice - 1]
    backup = ev.copy()

    if field == "date":
        ev[field] = ask_date("New date (DD-MM-YYYY): ").strftime("%d-%m-%Y")
    elif field in ("start", "end"):
        ev[field] = ask_time(f"New {field} time (HH:MM): ")
    elif field == "capacity":
        ev[field] = str(ask_int("New capacity: ", 1, 10000))
    else:
        ev[field] = ask_text(f"New {field}: ")

    if parse_time(ev["end"]) <= parse_time(ev["start"]):
        print("  End time must be after start time. Change cancelled.")
        ev.update(backup)
        return
    clashes = find_conflicts(events, ev, ignore_id=ev["id"])
    if clashes:
        print("  WARNING: updated event clashes with:",
              ", ".join(c["title"] for c in clashes))
    save_events(events)
    print("  Event updated.")


def delete_event(events, regs):
    print("\n--- Delete Event ---")
    ev = find_event(events, input("Enter event ID: ").strip())
    if not ev:
        print("  Event not found.")
        return
    if input(f"  Delete '{ev['title']}'? (y/n): ").strip().lower() == "y":
        events.remove(ev)
        regs[:] = [r for r in regs if r["event_id"] != ev["id"]]
        save_events(events)
        save_regs(regs)
        print("  Event deleted.")


# =====================================================================
# MODULE 4: SEARCH, FILTER & CONFLICT DETECTION
# =====================================================================

def find_conflicts(events, new_ev, ignore_id=None):
    """Return events at the same venue and date whose times overlap."""
    clashes = []
    ns, ne = parse_time(new_ev["start"]), parse_time(new_ev["end"])
    for e in events:
        if e["id"] == ignore_id:
            continue
        same_slot = (e["venue"].lower() == new_ev["venue"].lower()
                     and e["date"] == new_ev["date"])
        if same_slot:
            es, ee = parse_time(e["start"]), parse_time(e["end"])
            if es and ee and ns and ne and ns < ee and es < ne:
                clashes.append(e)
    return clashes


def search_menu(events, regs):
    print("\n--- Search / Filter ---")
    print("1. By keyword (title/venue/organizer)")
    print("2. By category")
    print("3. By date")
    choice = ask_int("Choose: ", 1, 3)
    if choice == 1:
        word = ask_text("Keyword: ").lower()
        results = [e for e in events if word in e["title"].lower()
                   or word in e["venue"].lower() or word in e["organizer"].lower()]
    elif choice == 2:
        cat = ask_category()
        results = [e for e in events if e["category"] == cat]
    else:
        d = ask_date("Date (DD-MM-YYYY): ").strftime("%d-%m-%Y")
        results = [e for e in events if e["date"] == d]
    print_events(results, regs)


# =====================================================================
# MODULE 5: REMINDER SYSTEM
# =====================================================================

def days_until(ev):
    d = event_date(ev)
    return None if d is None else (d - date.today()).days


def urgency(days):
    if days <= 1:
        return "HIGH"
    if days <= 3:
        return "MEDIUM"
    return "LOW"


def when_label(days):
    if days == 0:
        return "TODAY"
    if days == 1:
        return "TOMORROW"
    return f"in {days} days"


def get_upcoming(events, within_days):
    """Events from today up to 'within_days' days ahead, sorted by date."""
    result = []
    for e in events:
        n = days_until(e)
        if n is not None and 0 <= n <= within_days:
            result.append(e)
    return sort_events(result)


def show_reminders(events, within_days=7, title="UPCOMING EVENT REMINDERS"):
    upcoming = get_upcoming(events, within_days)
    print(f"\n===== {title} (next {within_days} days) =====")
    if not upcoming:
        print("  No events in this period.")
        return
    for e in upcoming:
        n = days_until(e)
        print(f"  [{urgency(n):<6}] {when_label(n):<10} | {e['title']} | "
              f"{e['date']} {e['start']}-{e['end']} | {e['venue']}")


def my_reminders(events, regs):
    """Reminders only for events a student has registered for."""
    print("\n--- My Reminders ---")
    roll = ask_roll_no()
    my_ids = {r["event_id"] for r in regs if r["roll_no"] == roll}
    mine = [e for e in events if e["id"] in my_ids]
    upcoming = [e for e in sort_events(mine)
                if days_until(e) is not None and days_until(e) >= 0]
    if not upcoming:
        print("  No upcoming registered events for this roll number.")
        return
    for e in upcoming:
        n = days_until(e)
        print(f"  [{urgency(n):<6}] {when_label(n):<10} | {e['title']} | "
              f"{e['date']} {e['start']} | {e['venue']}")


# =====================================================================
# MODULE 6: REGISTRATION, ANALYSIS & RECOMMENDATION
# =====================================================================

def reg_count(event_id, regs):
    return sum(1 for r in regs if r["event_id"] == event_id)


def seats_left(ev, regs):
    return int(ev["capacity"]) - reg_count(ev["id"], regs)


def register_student(events, regs):
    print("\n--- Register for Event ---")
    ev = find_event(events, input("Event ID: ").strip())
    if not ev:
        print("  Event not found.")
        return
    n = days_until(ev)
    if n is None or n < 0:
        print("  This event is already over.")
        return
    if seats_left(ev, regs) <= 0:
        print("  Sorry, event is full.")
        return
    roll = ask_roll_no()
    if any(r["event_id"] == ev["id"] and r["roll_no"] == roll for r in regs):
        print("  You are already registered for this event.")
        return
    name = ask_text("Student name: ")
    # Warn if the student has another event at an overlapping time
    my_ids = {r["event_id"] for r in regs if r["roll_no"] == roll}
    mine = [e for e in events if e["id"] in my_ids and e["date"] == ev["date"]]
    ns, ne = parse_time(ev["start"]), parse_time(ev["end"])
    for e in mine:
        if ns < parse_time(e["end"]) and parse_time(e["start"]) < ne:
            print(f"  WARNING: overlaps with your event '{e['title']}'.")
    regs.append({"event_id": ev["id"], "roll_no": roll, "name": name})
    save_regs(regs)
    print(f"  Registered for '{ev['title']}'. Seats left: {seats_left(ev, regs)}")


def popularity_ranking(events, regs):
    """Rank events by fill percentage of capacity."""
    ranked = []
    for e in events:
        cap = int(e["capacity"])
        pct = reg_count(e["id"], regs) / cap * 100 if cap else 0
        ranked.append((pct, e))
    ranked.sort(key=lambda x: x[0], reverse=True)
    return ranked


def show_analysis(events, regs):
    print("\n===== EVENT ANALYSIS =====")
    if not events:
        print("  No events available.")
        return
    # Category counts (dictionary)
    by_cat = {}
    for e in events:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + 1
    print("\nEvents per category:")
    for cat, count in sorted(by_cat.items(), key=lambda x: -x[1]):
        print(f"  {cat:<10} {'#' * count} ({count})")

    # Busiest venue
    by_venue = {}
    for e in events:
        by_venue[e["venue"]] = by_venue.get(e["venue"], 0) + 1
    venue, cnt = max(by_venue.items(), key=lambda x: x[1])
    print(f"\nBusiest venue: {venue} ({cnt} events)")

    # Popularity ranking
    print("\nMost popular events (by % seats filled):")
    for pct, e in popularity_ranking(events, regs)[:5]:
        print(f"  {e['title'][:30]:<32} {pct:5.1f}%  {'#' * int(pct // 10)}")


def recommend(events, regs):
    """Rule-based recommendation: score = interest match + closeness + popularity."""
    print("\n--- Event Recommendations ---")
    print("Select your interests (enter numbers separated by commas):")
    for i, c in enumerate(CATEGORIES, start=1):
        print(f"  {i}. {c}")
    raw = input("Interests: ").split(",")
    chosen = set()
    for item in raw:
        item = item.strip()
        if item.isdigit() and 1 <= int(item) <= len(CATEGORIES):
            chosen.add(CATEGORIES[int(item) - 1])
    if not chosen:
        print("  No valid interests entered.")
        return

    scored = []
    for e in events:
        n = days_until(e)
        if n is None or n < 0 or seats_left(e, regs) <= 0:
            continue
        score = 0
        if e["category"] in chosen:
            score += 50
        score += max(0, 30 - n)                     # sooner events score higher
        score += min(20, reg_count(e["id"], regs) * 2)  # popular events score higher
        scored.append((score, e))
    scored.sort(key=lambda x: x[0], reverse=True)

    if not scored:
        print("  No suitable events found.")
        return
    print("\nTop recommendations for you:")
    for score, e in scored[:3]:
        tag = "(matches interest)" if e["category"] in chosen else ""
        print(f"  {e['title']} | {e['date']} | {e['venue']} | score {score} {tag}")


def generate_report(events, regs):
    lines = ["COLLEGE EVENTS REPORT",
             f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
             "=" * 50,
             f"Total events: {len(events)}",
             f"Total registrations: {len(regs)}",
             f"Events in next 7 days: {len(get_upcoming(events, 7))}",
             "", "Events by category:"]
    by_cat = {}
    for e in events:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + 1
    for cat, count in by_cat.items():
        lines.append(f"  {cat}: {count}")
    lines += ["", "Event list:"]
    for e in sort_events(events):
        lines.append(f"  {e['date']} {e['start']}-{e['end']} | {e['title']} | "
                     f"{e['venue']} | {reg_count(e['id'], regs)}/{e['capacity']} registered")
    try:
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"  Report saved to {REPORT_FILE}")
    except OSError as err:
        print(f"  Could not write report: {err}")


# =====================================================================
# MAIN MENU
# =====================================================================

def run_tests():
    """Simple automated tests (python college_events.py --test)."""
    assert parse_date("31-02-2026") is None
    assert parse_date("15-08-2026") == date(2026, 8, 15)
    assert parse_time("25:00") is None
    assert parse_time("14:30") is not None

    base = [{"id": "1", "title": "A", "category": "Technical", "date": "10-10-2026",
             "start": "10:00", "end": "12:00", "venue": "Lab 3",
             "organizer": "x", "capacity": "10"}]
    overlap = {"id": "2", "title": "B", "category": "Technical", "date": "10-10-2026",
               "start": "11:00", "end": "13:00", "venue": "lab 3",
               "organizer": "x", "capacity": "10"}
    no_overlap = dict(overlap, start="12:00", end="13:00")
    other_venue = dict(overlap, venue="Hall")
    assert len(find_conflicts(base, overlap)) == 1
    assert find_conflicts(base, no_overlap) == []
    assert find_conflicts(base, other_venue) == []

    assert urgency(0) == "HIGH" and urgency(3) == "MEDIUM" and urgency(9) == "LOW"
    assert when_label(0) == "TODAY" and when_label(5) == "in 5 days"
    assert next_id(base) == "2"
    print("All tests passed.")


def main():
    events = load_events()
    regs = load_regs()
    print("=" * 50)
    print("   COLLEGE EVENT MANAGER & REMINDER SYSTEM")
    print("=" * 50)
    show_reminders(events, 3, "TODAY'S ALERTS")

    menu = """
1. View all events
2. View upcoming reminders (custom days)
3. Search / filter events
4. Add event
5. Edit event
6. Delete event
7. Register for an event
8. My reminders (registered events)
9. Event analysis
10. Recommend events
11. Generate report
0. Exit"""
    while True:
        print(menu)
        choice = input("Enter choice: ").strip()
        if choice == "1":
            print_events(events, regs)
        elif choice == "2":
            show_reminders(events, ask_int("Days ahead (1-90): ", 1, 90))
        elif choice == "3":
            search_menu(events, regs)
        elif choice == "4":
            add_event(events)
        elif choice == "5":
            edit_event(events)
        elif choice == "6":
            delete_event(events, regs)
        elif choice == "7":
            register_student(events, regs)
        elif choice == "8":
            my_reminders(events, regs)
        elif choice == "9":
            show_analysis(events, regs)
        elif choice == "10":
            recommend(events, regs)
        elif choice == "11":
            generate_report(events, regs)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("  Invalid choice. Enter a number from the menu.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_tests()
    else:
        try:
            main()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting. Goodbye!")
