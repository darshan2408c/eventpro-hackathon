# EventPro - Event Registration & Management System
# Problem Statement 6, UE26CS151A

import csv
import json
import os

EVENT_FILE = "events.csv"
PARTICIPANT_FILE = "participants.csv"
REGISTRATION_FILE = "registrations.json"
REPORT_FILE = "event_report.txt"
FEE = 500
LOW_LIMIT = 5

MENU_TEXT = """
1. Add event            10. Show participants of an event
2. Show all events      11. Top 3 popular events
3. Search events        12. Total revenue
4. Update event         13. Events with maximum participation
5. Delete event         14. Average registrations per event
6. Upcoming events      15. Category-wise participation
7. Add participant      16. Events with low registration
8. Register for event   17. Save summary report
9. Cancel registration  0. Exit
"""


# ---------- Decorator ----------

def auto_save(method):
    # Runs the method, then saves all data to files
    def wrapper(self):
        method(self)
        self.save_all()
    return wrapper


# ---------- Closure ----------

def make_low_checker(limit):
    # The inner function remembers 'limit' even after make_low_checker has finished
    def is_low(count):
        return count < limit
    return is_low


# ---------- Date validation ----------

def is_valid_date(text):
    # Checks the text is a real date in the form DD-MM-YYYY
    if len(text) != 10:
        return False
    if text[2] != "-" or text[5] != "-":
        return False
    day_text = text[0:2]
    month_text = text[3:5]
    year_text = text[6:10]
    if not (year_text.isdigit() and month_text.isdigit() and day_text.isdigit()):
        return False

    year = int(year_text)
    month = int(month_text)
    day = int(day_text)
    if month < 1 or month > 12:
        return False

    # Days in each month; February gets 29 days in a leap year
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    is_leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    if is_leap:
        days_in_month[1] = 29

    return 1 <= day <= days_in_month[month - 1]


def date_key(text):
    # Turns DD-MM-YYYY into YYYYMMDD, so text comparison follows date order
    return text[6:10] + text[3:5] + text[0:2]


def ask_valid_date(prompt):
    # Keeps asking until the user types a valid date
    while True:
        text = input(prompt)
        if is_valid_date(text):
            return text
        print("Invalid date. Use DD-MM-YYYY and a real calendar date.")


# ---------- Recursion and callbacks ----------

def find_recursive(items, value, get_key, index=0):
    # Checks one item, then calls itself for the next position
    if index == len(items):
        return None
    if get_key(items[index]) == value:
        return items[index]
    return find_recursive(items, value, get_key, index + 1)


def for_each(items, callback):
    # Calls the callback function on every item
    for item in items:
        callback(item)


# ---------- Generator ----------

def rows_of(items):
    # Yields one dictionary at a time, which is used when writing CSV files
    for item in items:
        yield item.to_dict()


# ---------- Classes ----------

class Event:
    def __init__(self, event_id, name, date, venue, category, capacity):
        self.event_id = event_id
        self.name = name
        self.date = date
        self.venue = venue
        self.category = category
        self.capacity = capacity

    def to_dict(self):
        return {"event_id": self.event_id, "name": self.name, "date": self.date,
                "venue": self.venue, "category": self.category, "capacity": self.capacity}


class Participant:
    def __init__(self, participant_id, name, contact):
        self.participant_id = participant_id
        self.name = name
        self.contact = contact

    def to_dict(self):
        return {"participant_id": self.participant_id, "name": self.name, "contact": self.contact}


class Registration:
    def __init__(self, reg_id, participant_id, event_id, fee, status):
        self.reg_id = reg_id
        self.participant_id = participant_id
        self.event_id = event_id
        self.fee = fee
        self.status = status

    def to_dict(self):
        return {"reg_id": self.reg_id, "participant_id": self.participant_id,
                "event_id": self.event_id, "fee": self.fee, "status": self.status}


class EventPro:
    def __init__(self):
        self.events = []
        self.participants = []
        self.registrations = []

    # ----- Loading and saving -----

    def load_all(self):
        if os.path.exists(EVENT_FILE):
            with open(EVENT_FILE, newline="") as f:
                for row in csv.DictReader(f):
                    row["capacity"] = int(row["capacity"])
                    self.events.append(Event(**row))

        if os.path.exists(PARTICIPANT_FILE):
            with open(PARTICIPANT_FILE, newline="") as f:
                for row in csv.DictReader(f):
                    self.participants.append(Participant(**row))

        if os.path.exists(REGISTRATION_FILE):
            with open(REGISTRATION_FILE) as f:
                for row in json.load(f):
                    self.registrations.append(Registration(**row))

        print(f"Loaded {len(self.events)} events, {len(self.participants)} participants, "
              f"{len(self.registrations)} registrations.")

    def save_all(self):
        with open(EVENT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["event_id", "name", "date", "venue", "category", "capacity"])
            writer.writeheader()
            writer.writerows(rows_of(self.events))

        with open(PARTICIPANT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["participant_id", "name", "contact"])
            writer.writeheader()
            writer.writerows(rows_of(self.participants))

        with open(REGISTRATION_FILE, "w") as f:
            json.dump(list(map(lambda r: r.to_dict(), self.registrations)), f, indent=4)

    # ----- Helper methods -----

    def find_event(self, event_id):
        return find_recursive(self.events, event_id, lambda e: e.event_id)

    def find_participant(self, participant_id):
        return find_recursive(self.participants, participant_id, lambda p: p.participant_id)

    def count_registered(self, event_id):
        active = filter(lambda r: r.status == "Registered" and r.event_id == event_id, self.registrations)
        return len(list(active))

    def total_registered(self):
        return len(list(filter(lambda r: r.status == "Registered", self.registrations)))

    def print_event(self, e):
        seats_left = e.capacity - self.count_registered(e.event_id)
        print(f"{e.event_id} | {e.name} | {e.date} | {e.venue} | {e.category} | "
              f"Capacity {e.capacity} | Seats left {seats_left}")

    def registrations_for(self, event_id):
        # Generator: yields active registrations for one event, one at a time
        for r in self.registrations:
            if r.event_id == event_id and r.status == "Registered":
                yield r

    # ----- A. Event management -----

    @auto_save
    def add_event(self):
        event_id = input("Event ID: ")
        if self.find_event(event_id) is not None:
            print("An event with this ID already exists.")
            return
        name = input("Event name: ")
        date = ask_valid_date("Date (DD-MM-YYYY): ")
        venue = input("Venue: ")
        category = input("Category: ")
        capacity = int(input("Maximum capacity: "))
        self.events.append(Event(event_id, name, date, venue, category, capacity))
        print("Event added.")

    def show_all_events(self):
        if len(self.events) == 0:
            print("No events yet.")
        for_each(self.events, self.print_event)

    def search_events(self):
        term = input("Enter event ID or name: ").lower()
        found = list(filter(lambda e: term == e.event_id.lower() or term in e.name.lower(), self.events))
        if len(found) == 0:
            print("No matching event.")
        for_each(found, self.print_event)

    @auto_save
    def update_event(self):
        event = self.find_event(input("Event ID to update: "))
        if event is None:
            print("Event not found.")
            return
        print("Press Enter to keep the old value.")
        new_name = input(f"Name [{event.name}]: ")
        if new_name != "":
            event.name = new_name
        new_date = input(f"Date [{event.date}]: ")
        while new_date != "" and not is_valid_date(new_date):
            print("Invalid date. Use DD-MM-YYYY and a real calendar date.")
            new_date = input(f"Date [{event.date}]: ")
        if new_date != "":
            event.date = new_date
        new_venue = input(f"Venue [{event.venue}]: ")
        if new_venue != "":
            event.venue = new_venue
        new_category = input(f"Category [{event.category}]: ")
        if new_category != "":
            event.category = new_category
        new_capacity = input(f"Capacity [{event.capacity}]: ")
        if new_capacity != "":
            event.capacity = int(new_capacity)
        print("Event updated.")

    @auto_save
    def delete_event(self):
        event = self.find_event(input("Event ID to delete: "))
        if event is None:
            print("Event not found.")
            return
        for r in self.registrations:
            if r.event_id == event.event_id:
                r.status = "Cancelled"
        self.events.remove(event)
        print("Event deleted.")

    def show_upcoming_events(self):
        today = ask_valid_date("Today's date (DD-MM-YYYY): ")
        upcoming = list(filter(lambda e: date_key(e.date) >= date_key(today), self.events))
        upcoming.sort(key=lambda e: date_key(e.date))
        if len(upcoming) == 0:
            print("No upcoming events.")
        for_each(upcoming, self.print_event)

    # ----- B. Participant registration -----

    @auto_save
    def add_participant(self):
        participant_id = input("Participant ID: ")
        if self.find_participant(participant_id) is not None:
            print("A participant with this ID already exists.")
            return
        name = input("Name: ")
        contact = input("Contact number: ")
        self.participants.append(Participant(participant_id, name, contact))
        print("Participant added.")

    @auto_save
    def register_for_event(self):
        participant_id = input("Participant ID: ")
        if self.find_participant(participant_id) is None:
            print("This participant is not registered. Add them first.")
            return

        event_id = input("Event ID: ")
        event = self.find_event(event_id)
        if event is None:
            print("Event not found.")
            return

        duplicate = list(filter(lambda r: r.participant_id == participant_id
                                and r.event_id == event_id and r.status == "Registered",
                                self.registrations))
        if len(duplicate) > 0:
            print("This participant is already registered for this event.")
            return

        if self.count_registered(event_id) >= event.capacity:
            print("Sorry, this event is full.")
            return

        reg_id = "R" + str(len(self.registrations) + 1)
        self.registrations.append(Registration(reg_id, participant_id, event_id, FEE, "Registered"))
        print(f"Registered. Your registration ID is {reg_id}.")

    @auto_save
    def cancel_registration(self):
        reg = find_recursive(self.registrations, input("Registration ID to cancel: "), lambda r: r.reg_id)
        if reg is None or reg.status != "Registered":
            print("No active registration with that ID.")
            return
        reg.status = "Cancelled"
        print("Registration cancelled.")

    def show_event_participants(self):
        event_id = input("Event ID: ")
        found = False
        for r in self.registrations_for(event_id):
            person = self.find_participant(r.participant_id)
            print(f"{r.reg_id} | {person.name} | {person.contact}")
            found = True
        if not found:
            print("No registrations for this event.")

    # ----- C. Event analytics -----

    def top_3_events(self):
        ranked = sorted(self.events, key=lambda e: self.count_registered(e.event_id), reverse=True)[:3]
        names = map(lambda e: e.name, ranked)
        counts = map(lambda e: self.count_registered(e.event_id), ranked)
        for name, count in zip(names, counts):
            print(f"{name} with {count} registrations")

    def total_revenue(self):
        print(f"Total registration revenue: Rs. {self.total_registered() * FEE}")

    def max_participation(self):
        counts = list(map(lambda e: self.count_registered(e.event_id), self.events))
        if len(counts) == 0 or max(counts) == 0:
            print("No registrations yet.")
            return
        best = max(counts)
        top = filter(lambda e: self.count_registered(e.event_id) == best, self.events)
        for e in top:
            print(f"{e.name} with {best} registrations")

    def average_per_event(self):
        if len(self.events) == 0:
            print("No events yet.")
            return
        average = self.total_registered() / len(self.events)
        print(f"Average registrations per event: {average:.2f}")

    def category_participation(self):
        totals = {}
        for e in self.events:
            totals[e.category] = totals.get(e.category, 0) + self.count_registered(e.event_id)
        if len(totals) == 0:
            print("No events yet.")
        for cat in totals:
            print(f"{cat}: {totals[cat]} registrations")

    def low_registration_events(self):
        is_low = make_low_checker(LOW_LIMIT)
        low = list(filter(lambda e: is_low(self.count_registered(e.event_id)), self.events))
        if len(low) == 0:
            print("No events with low registration.")
        for_each(low, self.print_event)

    # ----- D. Reports -----

    def report_lines(self):
        # Generator: yields the report one line at a time
        yield "EVENT SUMMARY REPORT"
        yield f"Total events: {len(self.events)}"
        yield f"Total participants: {len(self.participants)}"
        yield f"Total registrations: {self.total_registered()}"
        revenue = sum(map(lambda e: self.count_registered(e.event_id) * FEE, self.events))
        yield f"Total revenue: Rs. {revenue}"
        yield ""
        for e in self.events:
            count = self.count_registered(e.event_id)
            yield f"{e.name} ({e.date}, {e.venue}): {count} registered, Rs. {count * FEE}"

    def write_report(self):
        with open(REPORT_FILE, "w") as f:
            for line in self.report_lines():
                f.write(line + "\n")
        print(f"Report saved to {REPORT_FILE}")

    # ----- Main loop -----

    def run(self):
        self.load_all()

        # A dictionary of callbacks: each key is a menu choice, each value is a method
        actions = {
            "1": self.add_event,
            "2": self.show_all_events,
            "3": self.search_events,
            "4": self.update_event,
            "5": self.delete_event,
            "6": self.show_upcoming_events,
            "7": self.add_participant,
            "8": self.register_for_event,
            "9": self.cancel_registration,
            "10": self.show_event_participants,
            "11": self.top_3_events,
            "12": self.total_revenue,
            "13": self.max_participation,
            "14": self.average_per_event,
            "15": self.category_participation,
            "16": self.low_registration_events,
            "17": self.write_report,
        }

        while True:
            print(MENU_TEXT)
            choice = input("Choose an option: ")
            if choice == "0":
                self.save_all()
                print("Data saved. Goodbye!")
                break
            if choice in actions:
                actions[choice]()
            else:
                print("Invalid option.")


EventPro().run()
