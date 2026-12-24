import csv
import json
import datetime

FILES = {
    "students": "students.csv",
    "events": "events.csv",
    "registrations": "registrations.csv",
    "teams": "teams.json",
    "schedules": "schedules.json",
    "results": "results.json",
    "feedback": "feedback.csv"
}

POINTS = {1: 5, 2: 3, 3: 1}
MEDALS = {1: "Gold", 2: "Silver", 3: "Bronze"}


def save_csv(filename, records):
    if len(records) == 0:
        open(filename, "w").close()
        return
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def load_csv(filename):
    try:
        with open(filename, newline="") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []


def save_json(filename, records):
    with open(filename, "w") as f:
        json.dump(records, f, indent=4)


def load_json(filename):
    try:
        with open(filename) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_all(data):
    for name, filename in FILES.items():
        if filename.endswith(".csv"):
            save_csv(filename, data[name])
        else:
            save_json(filename, data[name])
    print("All data saved.")


def load_all():
    data = {}
    for name, filename in FILES.items():
        if filename.endswith(".csv"):
            data[name] = load_csv(filename)
        else:
            data[name] = load_json(filename)
    return data


def find(records, key, value):
    for record in records:
        if record[key] == value:
            return record
    return None


def new_id(records, key, prefix):
    number = len(records) + 1
    while find(records, key, prefix + str(number)):
        number += 1
    return prefix + str(number)


def ask_text(message):
    while True:
        text = input(message).strip()
        if text != "":
            return text
        print("This cannot be empty.")


def ask_number(message):
    while True:
        text = input(message).strip()
        if text.isdigit():
            return int(text)
        print("Please type a whole number.")


def ask_choice(message, options):
    while True:
        text = input(message).strip().title()
        if text in options:
            return text
        print("Choose one of:", ", ".join(options))


def ask_age_category():
    while True:
        text = input("Age category (Open or like 17-20): ").strip()
        if text.lower() == "open":
            return "Open"
        parts = text.split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return text
        print("Type Open or a range like 17-20.")


def ask_date(message):
    while True:
        text = input(message).strip()
        if len(text) == 10 and text[4] == "-" and text[7] == "-":
            return text
        print("Use YYYY-MM-DD like 2026-12-30.")


def ask_time(message):
    while True:
        text = input(message).strip()
        parts = text.split(":")
        if len(text) == 5 and len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            if int(parts[0]) < 24 and int(parts[1]) < 60:
                return text
        print("Use HH:MM like 09:30.")


def event_name(data, event_id):
    event = find(data["events"], "event_id", event_id)
    if event:
        return event["name"]
    return "Unknown"


def department_of(data, who):
    student = find(data["students"], "srn", who)
    if student:
        return student["department"]
    team = find(data["teams"], "team_id", who)
    if team:
        return team["department"]
    return ""


def count_registrations(data, event_id):
    total = 0
    for r in data["registrations"]:
        if r["event_id"] == event_id:
            total += 1
    return total


def event_participants(data, event_id):
    event = find(data["events"], "event_id", event_id)
    people = []
    if event["type"] == "Team":
        for t in data["teams"]:
            if t["event_id"] == event_id:
                people.append(t["team_id"])
    else:
        for r in data["registrations"]:
            if r["event_id"] == event_id:
                people.append(r["srn"])
    return people


def add_student(data):
    srn = ask_text("SRN: ")
    if find(data["students"], "srn", srn):
        print("This student is already registered.")
        return
    name = ask_text("Name: ")
    department = ask_text("Department: ")
    semester = ask_text("Semester: ")
    section = ask_text("Section: ")
    gender = ask_choice("Gender (Male/Female): ", ["Male", "Female"])
    age = ask_number("Age: ")
    contact = ask_text("Contact number: ")
    data["students"].append({
        "srn": srn, "name": name, "department": department,
        "semester": semester, "section": section, "gender": gender,
        "age": age, "contact": contact
    })
    print("Student added.")


def add_event(data):
    event_id = ask_text("Event ID: ")
    if find(data["events"], "event_id", event_id):
        print("This event ID already exists.")
        return
    name = ask_text("Event name: ")
    category = ask_choice("Category (Athletics/Indoor/Outdoor/Team Sports): ",
                          ["Athletics", "Indoor", "Outdoor", "Team Sports"])
    event_type = ask_choice("Type (Individual/Team): ", ["Individual", "Team"])
    age_category = ask_age_category()
    gender_category = ask_choice("Gender category (Male/Female/Mixed): ",
                                 ["Male", "Female", "Mixed"])
    maximum = ask_number("Maximum participants: ")
    date = ask_date("Event date (YYYY-MM-DD): ")
    venue = ask_text("Venue: ")
    data["events"].append({
        "event_id": event_id, "name": name, "category": category,
        "type": event_type, "age_category": age_category,
        "gender_category": gender_category, "max_participants": maximum,
        "date": date, "venue": venue, "status": "Scheduled"
    })
    print("Event added.")


def show_all(data):
    print("\nSTUDENTS")
    for s in data["students"]:
        print(s["srn"], "|", s["name"], "|", s["department"], "|", s["gender"], "|", s["age"])
    print("\nEVENTS")
    for e in data["events"]:
        print(e["event_id"], "|", e["name"], "|", e["type"], "|", e["gender_category"],
              "|", e["age_category"], "|", e["status"])


def search_students(data):
    word = input("Enter SRN, name or department: ").strip().lower()
    found = False
    for s in data["students"]:
        if word == s["srn"].lower() or word in s["name"].lower() or word in s["department"].lower():
            print(s["srn"], "|", s["name"], "|", s["department"], "|", s["gender"])
            found = True
    if not found:
        print("No match found.")


def update_record(data):
    kind = ask_choice("Update a Student or Event? ", ["Student", "Event"])
    if kind == "Student":
        record = find(data["students"], "srn", input("SRN: ").strip())
    else:
        record = find(data["events"], "event_id", input("Event ID: ").strip())
    if record is None:
        print("Record not found.")
        return
    print("Fields:", ", ".join(record.keys()))
    field = input("Which field do you want to change? ").strip()
    if field not in record or field in ("srn", "event_id"):
        print("You cannot change that field.")
        return
    record[field] = ask_text("New value: ")
    print("Updated.")


def delete_record(data):
    kind = ask_choice("Delete a Student or Event? ", ["Student", "Event"])
    if kind == "Student":
        record = find(data["students"], "srn", input("SRN: ").strip())
        if record is None:
            print("Student not found.")
            return
        data["students"].remove(record)
        data["registrations"] = [r for r in data["registrations"] if r["srn"] != record["srn"]]
    else:
        record = find(data["events"], "event_id", input("Event ID: ").strip())
        if record is None:
            print("Event not found.")
            return
        data["events"].remove(record)
        data["registrations"] = [r for r in data["registrations"] if r["event_id"] != record["event_id"]]
        data["schedules"] = [s for s in data["schedules"] if s["event_id"] != record["event_id"]]
        data["results"] = [r for r in data["results"] if r["event_id"] != record["event_id"]]
    print("Deleted.")


def create_team(data):
    team_id = ask_text("Team ID: ")
    if find(data["teams"], "team_id", team_id):
        print("This team ID already exists.")
        return
    team_name = ask_text("Team name: ")
    department = ask_text("Department: ")
    captain = ask_text("Team captain SRN: ")
    if find(data["students"], "srn", captain) is None:
        print("The captain is not a registered student.")
        return
    members = [captain]
    while True:
        srn = input("Add a member SRN (press Enter to stop): ").strip()
        if srn == "":
            break
        if find(data["students"], "srn", srn) is None:
            print("Not a registered student.")
        elif srn in members:
            print("Already in the team.")
        else:
            members.append(srn)
    sport = ask_text("Sport category: ")
    data["teams"].append({
        "team_id": team_id, "team_name": team_name, "department": department,
        "captain": captain, "members": members, "sport_category": sport,
        "event_id": ""
    })
    print("Team created.")


def show_teams(data):
    for t in data["teams"]:
        print(t["team_id"], "|", t["team_name"], "|", t["department"], "| Captain:", t["captain"],
              "| Members:", ", ".join(t["members"]))


def eligibility_problem(data, student, event):
    if event["status"] in ("Completed", "Cancelled"):
        return "Registration is closed for this event."
    if event["gender_category"] != "Mixed" and event["gender_category"] != student["gender"]:
        return "Gender does not match the event category."
    if event["age_category"] != "Open":
        low, high = event["age_category"].split("-")
        age = int(student["age"])
        if age < int(low) or age > int(high):
            return "Age is outside the event age category."
    for r in data["registrations"]:
        if r["srn"] == student["srn"] and r["event_id"] == event["event_id"]:
            return "This student is already registered for this event."
    if count_registrations(data, event["event_id"]) >= int(event["max_participants"]):
        return "This event is full."
    return ""


def register_checked(data, student, event):
    problem = eligibility_problem(data, student, event)
    if problem != "":
        print(problem)
        return False
    data["registrations"].append({
        "reg_id": new_id(data["registrations"], "reg_id", "R"),
        "srn": student["srn"],
        "event_id": event["event_id"],
        "date": str(datetime.date.today()),
        "status": "Registered"
    })
    print("Registered", student["srn"], "for", event["name"])
    return True


def register_individual(data):
    student = find(data["students"], "srn", input("Student SRN: ").strip())
    event = find(data["events"], "event_id", input("Event ID: ").strip())
    if student is None:
        print("Student is not registered.")
        return
    if event is None:
        print("Event not found.")
        return
    if event["type"] != "Individual":
        print("This is a team event. Use team registration.")
        return
    register_checked(data, student, event)


def register_team(data):
    team = find(data["teams"], "team_id", input("Team ID: ").strip())
    event = find(data["events"], "event_id", input("Event ID: ").strip())
    if team is None or event is None:
        print("Team or event not found.")
        return
    if event["type"] != "Team":
        print("This is not a team event.")
        return
    if team["event_id"] != "":
        print("This team is already registered for an event.")
        return
    students = []
    for srn in team["members"]:
        student = find(data["students"], "srn", srn)
        if student is None:
            print(srn, "is not a registered student.")
            return
        problem = eligibility_problem(data, student, event)
        if problem != "":
            print(srn + ":", problem)
            return
        students.append(student)
    for student in students:
        register_checked(data, student, event)
    team["event_id"] = event["event_id"]
    print("Team registered.")


def assign_student(data):
    student = find(data["students"], "srn", input("Student SRN: ").strip())
    event = find(data["events"], "event_id", input("Event ID: ").strip())
    if student is None or event is None:
        print("Student or event not found.")
        return
    if event["type"] == "Individual":
        register_checked(data, student, event)
        return
    team = find(data["teams"], "team_id", input("Team ID: ").strip())
    if team is None:
        print("Team not found.")
        return
    if student["srn"] in team["members"]:
        print("Already in this team.")
        return
    if team["event_id"] == event["event_id"]:
        if not register_checked(data, student, event):
            return
    team["members"].append(student["srn"])
    print("Student added to the team.")


def show_participants(data):
    choice = ask_choice("Show by Department, Event or Gender: ", ["Department", "Event", "Gender"])
    value = input("Enter the " + choice.lower() + ": ").strip().lower()
    for s in data["students"]:
        events = [r["event_id"] for r in data["registrations"] if r["srn"] == s["srn"]]
        if len(events) == 0:
            continue
        if choice == "Department":
            match = s["department"].lower() == value
        elif choice == "Gender":
            match = s["gender"].lower() == value
        else:
            match = value in [e.lower() for e in events]
        if match:
            print(s["srn"], "|", s["name"], "|", s["department"], "|", s["gender"], "|", events)


def find_conflicts(data, new):
    problems = []
    for old in data["schedules"]:
        if old["date"] != new["date"]:
            continue
        overlap = new["start_time"] < old["end_time"] and old["start_time"] < new["end_time"]
        if not overlap:
            continue
        if old["venue"].lower() == new["venue"].lower():
            problems.append("Venue " + old["venue"] + " is busy with event " + old["event_id"])
        for person in new["participants"]:
            if person in old["participants"]:
                problems.append(person + " is already in event " + old["event_id"] + " at that time")
    return problems


def schedule_event(data):
    event = find(data["events"], "event_id", input("Event ID: ").strip())
    if event is None:
        print("Event not found.")
        return
    if find(data["schedules"], "event_id", event["event_id"]):
        print("This event is already scheduled.")
        return
    date = ask_date("Event date (YYYY-MM-DD): ")
    start = ask_time("Start time (HH:MM): ")
    end = ask_time("End time (HH:MM): ")
    venue = ask_text("Venue: ")
    if end <= start:
        print("End time must be after start time.")
        return
    new = {
        "schedule_id": new_id(data["schedules"], "schedule_id", "S"),
        "event_id": event["event_id"], "date": date, "start_time": start,
        "end_time": end, "venue": venue,
        "participants": event_participants(data, event["event_id"])
    }
    problems = find_conflicts(data, new)
    if len(problems) > 0:
        for p in problems:
            print("Conflict:", p)
        print("Event was not scheduled.")
        return
    data["schedules"].append(new)
    print("Event scheduled.")


def show_schedules(data):
    for s in data["schedules"]:
        print(s["schedule_id"], "|", event_name(data, s["event_id"]), "|", s["date"], "|",
              s["start_time"], "-", s["end_time"], "|", s["venue"], "|", ", ".join(s["participants"]))


def update_status(data):
    event = find(data["events"], "event_id", input("Event ID: ").strip())
    if event is None:
        print("Event not found.")
        return
    event["status"] = ask_choice("New status (Scheduled/Ongoing/Completed/Cancelled): ",
                                 ["Scheduled", "Ongoing", "Completed", "Cancelled"])
    print("Status updated.")


def record_result(data):
    event = find(data["events"], "event_id", input("Event ID: ").strip())
    if event is None:
        print("Event not found.")
        return
    if event["status"] != "Completed":
        print("Results can only be recorded for completed events.")
        return
    who = input("Student SRN or Team ID: ").strip()
    if who not in event_participants(data, event["event_id"]):
        print("This participant is not registered for the event.")
        return
    for r in data["results"]:
        if r["event_id"] == event["event_id"] and r["participant"] == who:
            print("A result is already recorded for this participant.")
            return
    position = ask_number("Position (1, 2, 3...): ")
    if position < 1:
        print("Position must be 1 or more.")
        return
    for r in data["results"]:
        if r["event_id"] == event["event_id"] and r["position"] == position:
            print("Another participant already has this position.")
            return
    score = ask_text("Score / timing / distance: ")
    data["results"].append({
        "result_id": new_id(data["results"], "result_id", "RS"),
        "event_id": event["event_id"], "participant": who, "position": position,
        "score": score, "points": POINTS.get(position, 0),
        "medal": MEDALS.get(position, "")
    })
    print("Result saved. Points:", POINTS.get(position, 0), "| Medal:", MEDALS.get(position, "None"))


def show_event_results(data):
    event_id = input("Event ID: ").strip()
    results = [r for r in data["results"] if r["event_id"] == event_id]
    if len(results) == 0:
        print("No results yet.")
        return
    for r in sorted(results, key=lambda r: r["position"]):
        print("Position", r["position"], "|", r["participant"], "| score:", r["score"],
              "| points:", r["points"], "| medal:", r["medal"] or "None")


def make_certificate(data):
    event_id = input("Event ID: ").strip()
    for r in data["results"]:
        if r["event_id"] == event_id and r["medal"] != "":
            print("\n==============================")
            print("CERTIFICATE OF ACHIEVEMENT")
            print(r["participant"], "won the", r["medal"], "medal in", event_name(data, event_id))
            print("==============================")


def department_stats(data):
    stats = {}
    for s in data["students"]:
        d = stats.setdefault(s["department"], {"students": 0, "participants": set(), "events": set(),
                                               "gold": 0, "silver": 0, "bronze": 0, "points": 0})
        d["students"] += 1
    for r in data["registrations"]:
        student = find(data["students"], "srn", r["srn"])
        if student:
            d = stats[student["department"]]
            d["participants"].add(r["srn"])
            d["events"].add(r["event_id"])
    for res in data["results"]:
        dept = department_of(data, res["participant"])
        if dept in stats:
            stats[dept]["points"] += res["points"]
            if res["medal"] != "":
                stats[dept][res["medal"].lower()] += 1
    return stats


def ranked_departments(stats):
    return sorted(stats.items(), key=lambda item: item[1]["points"], reverse=True)


def student_totals(data):
    totals = {}
    for res in data["results"]:
        if find(data["students"], "srn", res["participant"]):
            t = totals.setdefault(res["participant"], {"points": 0, "medals": 0})
            t["points"] += res["points"]
            if res["medal"] != "":
                t["medals"] += 1
    return totals


def top_athletes(data, count):
    totals = student_totals(data)
    ranked = sorted(totals.items(), key=lambda item: item[1]["points"], reverse=True)
    return ranked[:count]


def student_name(data, srn):
    student = find(data["students"], "srn", srn)
    if student:
        return student["name"]
    return srn


def top_students(data):
    for i, (srn, t) in enumerate(top_athletes(data, 3), start=1):
        print(i, srn, student_name(data, srn), "-", t["points"], "points")


def show_department_points(data):
    for name, d in department_stats(data).items():
        print(name, "-", d["points"], "points")


def show_medal_tally(data):
    for name, d in ranked_departments(department_stats(data)):
        total = d["gold"] + d["silver"] + d["bronze"]
        print(name, "| Gold:", d["gold"], "| Silver:", d["silver"], "| Bronze:", d["bronze"], "| Total:", total)


def best_department(data):
    ranking = ranked_departments(department_stats(data))
    if len(ranking) == 0:
        print("No data yet.")
        return
    print("Highest points:", ranking[0][0], "with", ranking[0][1]["points"], "points")


def best_athlete(data):
    totals = student_totals(data)
    if len(totals) == 0:
        print("No results yet.")
        return
    best = max(totals.items(), key=lambda item: (item[1]["medals"], item[1]["points"]))
    print("Best athlete:", student_name(data, best[0]), "-", best[1]["medals"], "medals,", best[1]["points"], "points")


def participants_per_event(data):
    for e in data["events"]:
        print(e["name"], "-", count_registrations(data, e["event_id"]), "participants")


def popular_events(data):
    if len(data["events"]) == 0:
        print("No events yet.")
        return
    counts = {}
    for e in data["events"]:
        counts[e["name"]] = count_registrations(data, e["event_id"])
    highest = max(counts.values())
    for name, number in counts.items():
        if number == highest:
            print("Most popular:", name, "with", number, "registrations")


def participation_percentage(data):
    for name, d in department_stats(data).items():
        percent = round(len(d["participants"]) / d["students"] * 100, 1)
        print(name, "-", percent, "% of students participate")


def multiple_event_students(data):
    counts = {}
    for r in data["registrations"]:
        counts[r["srn"]] = counts.get(r["srn"], 0) + 1
    found = False
    for srn, number in counts.items():
        if number > 1:
            print(student_name(data, srn), "is in", number, "events")
            found = True
    if not found:
        print("No student is in more than one event.")


def compare_individual_team(data):
    summary = {"Individual": [0, 0], "Team": [0, 0]}
    for res in data["results"]:
        event = find(data["events"], "event_id", res["event_id"])
        if event:
            summary[event["type"]][0] += 1
            summary[event["type"]][1] += res["points"]
    for kind, values in summary.items():
        print(kind, "events - results:", values[0], "| total points:", values[1])


def winner_summaries(data):
    for e in data["events"]:
        winner = "-"
        runner = "-"
        for res in data["results"]:
            if res["event_id"] == e["event_id"]:
                if res["position"] == 1:
                    winner = res["participant"]
                if res["position"] == 2:
                    runner = res["participant"]
        print(e["name"], "| Winner:", winner, "| Runner-up:", runner)


def average_scores(data):
    for e in data["events"]:
        scores = []
        for res in data["results"]:
            if res["event_id"] == e["event_id"]:
                try:
                    scores.append(float(res["score"]))
                except ValueError:
                    pass
        if len(scores) > 0:
            print(e["name"], "- average score:", round(sum(scores) / len(scores), 2))
        else:
            print(e["name"], "- no numeric scores")


def gender_statistics(data):
    counts = {}
    for srn in set(r["srn"] for r in data["registrations"]):
        student = find(data["students"], "srn", srn)
        if student:
            counts[student["gender"]] = counts.get(student["gender"], 0) + 1
    for gender, number in counts.items():
        print(gender, "-", number, "participants")


def student_report(data, srn):
    student = find(data["students"], "srn", srn)
    if student is None:
        print("Student not found.")
        return
    print("\n--- STUDENT REPORT ---")
    for key, value in student.items():
        print(key + ":", value)
    print("Participation history:")
    for r in data["registrations"]:
        if r["srn"] == srn:
            print(" -", event_name(data, r["event_id"]), "| status:", r["status"])
    print("Event-wise results:")
    total = 0
    medals = []
    for res in data["results"]:
        if res["participant"] == srn:
            name = event_name(data, res["event_id"])
            print(" -", name, "| position:", res["position"], "| points:", res["points"])
            total += res["points"]
            if res["medal"] != "":
                medals.append(res["medal"] + " in " + name)
    print("Medals won:", medals if medals else "None")
    print("Total points:", total)
    print("Achievements:", medals if medals else "None yet")


def event_report(data, event_id):
    event = find(data["events"], "event_id", event_id)
    if event is None:
        print("Event not found.")
        return
    print("\n--- EVENT REPORT ---")
    for key, value in event.items():
        print(key + ":", value)
    print("Total registered participants:", count_registrations(data, event_id))
    print("Participating teams:", [t["team_name"] for t in data["teams"] if t["event_id"] == event_id])
    for s in data["schedules"]:
        if s["event_id"] == event_id:
            print("Schedule:", s["date"], s["start_time"], "-", s["end_time"], "at", s["venue"])
    results = [r for r in data["results"] if r["event_id"] == event_id]
    for res in sorted(results, key=lambda r: r["position"]):
        label = {1: "Winner", 2: "Runner-up"}.get(res["position"], "Position " + str(res["position"]))
        print(label + ":", res["participant"], "| medal:", res["medal"] or "None")


def department_report(data, dept):
    stats = department_stats(data)
    if dept not in stats:
        print("Department not found.")
        return
    d = stats[dept]
    names = [name for name, _ in ranked_departments(stats)]
    print("\n--- DEPARTMENT REPORT:", dept, "---")
    print("Registered participants:", len(d["participants"]))
    print("Events participated in:", len(d["events"]))
    print("Gold:", d["gold"], "| Silver:", d["silver"], "| Bronze:", d["bronze"])
    print("Total points:", d["points"])
    print("Department rank:", names.index(dept) + 1)


def overall_report(data):
    stats = department_stats(data)
    ranking = ranked_departments(stats)
    print("\n--- OVERALL SPORTS MEET REPORT ---")
    print("Total registered students:", len(data["students"]))
    print("Total events conducted:", len([e for e in data["events"] if e["status"] == "Completed"]))
    print("Total individual participants:", len(set(r["srn"] for r in data["registrations"])))
    print("Total participating teams:", len([t for t in data["teams"] if t["event_id"] != ""]))
    print("Total medals awarded:", len([r for r in data["results"] if r["medal"] != ""]))
    print("Department-wise medal tally:")
    for name, d in ranking:
        print(" ", name, "- Gold:", d["gold"], "Silver:", d["silver"], "Bronze:", d["bronze"])
    print("Top 3 departments:", [name for name, _ in ranking[:3]])
    print("Top 3 athletes:", [(student_name(data, srn), t["points"]) for srn, t in top_athletes(data, 3)])
    counts = {}
    for e in data["events"]:
        counts[e["name"]] = count_registrations(data, e["event_id"])
    if len(counts) > 0:
        best = max(counts, key=counts.get)
        print("Most popular event:", best, "with", counts[best], "registrations")
    print("Overall rankings:")
    for i, (name, d) in enumerate(ranking, start=1):
        print(" ", i, name, "-", d["points"], "points")


def add_feedback(data):
    feedback_id = ask_text("Feedback ID: ")
    if find(data["feedback"], "feedback_id", feedback_id):
        print("This Feedback ID is already used.")
        return
    srn = ask_text("Student SRN: ")
    if find(data["students"], "srn", srn) is None:
        print("Feedback must come from a registered student.")
        return
    name = ask_text("Event name: ")
    event = None
    for e in data["events"]:
        if e["name"].lower() == name.lower():
            event = e
    if event is None:
        print("No event with that name.")
        return
    message = ask_text("Feedback message: ")
    rating = ask_number("Rating (1 to 5): ")
    while rating < 1 or rating > 5:
        print("Rating must be between 1 and 5.")
        rating = ask_number("Rating (1 to 5): ")
    data["feedback"].append({
        "feedback_id": feedback_id, "srn": srn, "event_name": event["name"],
        "message": message, "rating": rating
    })
    print("Feedback added.")


def print_feedback(records):
    if len(records) == 0:
        print("No feedback found.")
        return
    for f in records:
        print(f["feedback_id"], "|", f["srn"], "|", f["event_name"], "| rating:", f["rating"], "|", f["message"])


def search_feedback(data):
    word = input("Enter Student ID or Event Name: ").strip().lower()
    found = [f for f in data["feedback"] if word == f["srn"].lower() or word in f["event_name"].lower()]
    print_feedback(found)


def average_ratings(data):
    totals = {}
    for f in data["feedback"]:
        totals.setdefault(f["event_name"], []).append(int(f["rating"]))
    if len(totals) == 0:
        print("No feedback yet.")
    for name, ratings in totals.items():
        print(name, "- average rating:", round(sum(ratings) / len(ratings), 2))


def manage_menu(data):
    while True:
        print("\n=== A. STUDENTS, TEAMS AND EVENTS ===")
        print("1. Add student")
        print("2. Add event")
        print("3. Show all students and events")
        print("4. Search student")
        print("5. Update student or event")
        print("6. Delete student or event")
        print("7. Create team")
        print("8. Show teams")
        print("9. Assign student to an event")
        print("10. Show participants by department, event or gender")
        print("0. Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            add_student(data)
        elif choice == "2":
            add_event(data)
        elif choice == "3":
            show_all(data)
        elif choice == "4":
            search_students(data)
        elif choice == "5":
            update_record(data)
        elif choice == "6":
            delete_record(data)
        elif choice == "7":
            create_team(data)
        elif choice == "8":
            show_teams(data)
        elif choice == "9":
            assign_student(data)
        elif choice == "10":
            show_participants(data)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def events_menu(data):
    while True:
        print("\n=== B. REGISTRATION, SCHEDULE AND RESULTS ===")
        print("1. Register student for an individual event")
        print("2. Register team for a team event")
        print("3. Schedule an event")
        print("4. Show schedules")
        print("5. Update event status")
        print("6. Record event result")
        print("7. Show event results")
        print("8. Print certificates")
        print("0. Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            register_individual(data)
        elif choice == "2":
            register_team(data)
        elif choice == "3":
            schedule_event(data)
        elif choice == "4":
            show_schedules(data)
        elif choice == "5":
            update_status(data)
        elif choice == "6":
            record_result(data)
        elif choice == "7":
            show_event_results(data)
        elif choice == "8":
            make_certificate(data)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def analytics_menu(data):
    while True:
        print("\n=== C. PERFORMANCE AND MEDAL ANALYTICS ===")
        print("1. Top 3 students")
        print("2. Department-wise points")
        print("3. Department-wise medal tally")
        print("4. Department with highest points")
        print("5. Best-performing athlete")
        print("6. Participants in each event")
        print("7. Most popular events")
        print("8. Participation percentage by department")
        print("9. Students in multiple events")
        print("10. Individual vs team performance")
        print("11. Winners and runners-up")
        print("12. Average score of each event")
        print("13. Gender-wise participation")
        print("0. Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            top_students(data)
        elif choice == "2":
            show_department_points(data)
        elif choice == "3":
            show_medal_tally(data)
        elif choice == "4":
            best_department(data)
        elif choice == "5":
            best_athlete(data)
        elif choice == "6":
            participants_per_event(data)
        elif choice == "7":
            popular_events(data)
        elif choice == "8":
            participation_percentage(data)
        elif choice == "9":
            multiple_event_students(data)
        elif choice == "10":
            compare_individual_team(data)
        elif choice == "11":
            winner_summaries(data)
        elif choice == "12":
            average_scores(data)
        elif choice == "13":
            gender_statistics(data)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def reports_menu(data):
    while True:
        print("\n=== D. REPORTS AND DATA ===")
        print("1. Save all data")
        print("2. Student report")
        print("3. Event report")
        print("4. Department report")
        print("5. Overall report")
        print("0. Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            save_all(data)
        elif choice == "2":
            student_report(data, input("Enter SRN: ").strip())
        elif choice == "3":
            event_report(data, input("Enter event ID: ").strip())
        elif choice == "4":
            department_report(data, input("Enter department: ").strip())
        elif choice == "5":
            overall_report(data)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def feedback_menu(data):
    while True:
        print("\n=== E. FEEDBACK AND HELP DESK ===")
        print("1. Add feedback")
        print("2. Show all feedback")
        print("3. Search feedback")
        print("4. Average rating of each event")
        print("5. Save feedback to CSV")
        print("6. Show previously saved feedback")
        print("0. Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            add_feedback(data)
        elif choice == "2":
            print_feedback(data["feedback"])
        elif choice == "3":
            search_feedback(data)
        elif choice == "4":
            average_ratings(data)
        elif choice == "5":
            save_csv(FILES["feedback"], data["feedback"])
            print("Feedback saved.")
        elif choice == "6":
            print_feedback(load_csv(FILES["feedback"]))
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


def main_menu(data):
    while True:
        print("\n===== SPORTSYNC =====")
        print("1. Students, teams and events")
        print("2. Registration, schedule and results")
        print("3. Performance and medal analytics")
        print("4. Reports and data")
        print("5. Feedback and help desk")
        print("0. Save and exit")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            manage_menu(data)
        elif choice == "2":
            events_menu(data)
        elif choice == "3":
            analytics_menu(data)
        elif choice == "4":
            reports_menu(data)
        elif choice == "5":
            feedback_menu(data)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    data = load_all()
    main_menu(data)
    save_all(data)
