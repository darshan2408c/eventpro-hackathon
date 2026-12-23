
# ============================================================
# EVENTPRO - EVENT REGISTRATION & MANAGEMENT SYSTEM
# Problem Statement 6, UE26CS151A
# ============================================================

import csv
import json
import os
import matplotlib.pyplot as plt

EVENT_FILE = "events.csv"
PARTICIPANT_FILE = "participants.csv"
REGISTRATION_FILE = "registrations.json"
REPORT_FILE = "event_report.txt"
GRAPH_FILE = "event_dashboard.png"

FEE = 500
LOW_LIMIT = 5

MENU_TEXT = """
================ EVENTPRO SYSTEM ================

1. Add event                 10. Show event participants
2. Show all events           11. Top 3 popular events
3. Search events             12. Total revenue
4. Update event              13. Maximum participation
5. Delete event              14. Average registrations
6. Upcoming events           15. Category-wise participation
7. Add participant           16. Low registration events
8. Register for event        17. Save summary report
9. Cancel registration       18. View graphical analytics

0. Exit

==================================================
"""


# ---------------- DECORATOR ----------------

def auto_save(method):
    def wrapper(self):
        method(self)
        self.save_all()
    return wrapper


# ---------------- CLOSURE ----------------

def make_low_checker(limit):
    def is_low(count):
        return count < limit
    return is_low


# ---------------- DATE VALIDATION ----------------

def is_valid_date(text):

    if len(text) != 10:
        return False

    if text[2] != "-" or text[5] != "-":
        return False

    day_text = text[0:2]
    month_text = text[3:5]
    year_text = text[6:10]

    if not (day_text.isdigit() and
            month_text.isdigit() and
            year_text.isdigit()):
        return False

    day = int(day_text)
    month = int(month_text)
    year = int(year_text)

    if month < 1 or month > 12:
        return False

    days_in_month = [
        31, 28, 31, 30, 31, 30,
        31, 31, 30, 31, 30, 31
    ]

    is_leap = (
        year % 4 == 0 and
        (year % 100 != 0 or year % 400 == 0)
    )

    if is_leap:
        days_in_month[1] = 29

    return 1 <= day <= days_in_month[month - 1]


def date_key(text):
    return text[6:10] + text[3:5] + text[0:2]


def ask_valid_date(prompt):

    while True:
        text = input(prompt)

        if is_valid_date(text):
            return text

        print("Invalid date. Use DD-MM-YYYY.")


def ask_integer(prompt, minimum=None):

    while True:
        try:
            value = int(input(prompt))

            if minimum is not None and value < minimum:
                print(f"Enter a value of at least {minimum}.")
                continue

            return value

        except ValueError:
            print("Please enter a valid integer.")


# ---------------- RECURSION AND CALLBACKS ----------------

def find_recursive(items, value, get_key, index=0):

    if index == len(items):
        return None

    if get_key(items[index]) == value:
        return items[index]

    return find_recursive(items, value, get_key, index + 1)


def for_each(items, callback):

    for item in items:
        callback(item)


# ---------------- GENERATOR ----------------

def rows_of(items):

    for item in items:
        yield item.to_dict()


# ---------------- CLASSES ----------------

class Event:

    def __init__(self, event_id, name, date,
                 venue, category, capacity):

        self.event_id = event_id
        self.name = name
        self.date = date
        self.venue = venue
        self.category = category
        self.capacity = capacity

    def to_dict(self):

        return {
            "event_id": self.event_id,
            "name": self.name,
            "date": self.date,
            "venue": self.venue,
            "category": self.category,
            "capacity": self.capacity
        }


class Participant:

    def __init__(self, participant_id, name, contact):

        self.participant_id = participant_id
        self.name = name
        self.contact = contact

    def to_dict(self):

        return {
            "participant_id": self.participant_id,
            "name": self.name,
            "contact": self.contact
        }


class Registration:

    def __init__(self, reg_id, participant_id,
                 event_id, fee, status):

        self.reg_id = reg_id
        self.participant_id = participant_id
        self.event_id = event_id
        self.fee = fee
        self.status = status

    def to_dict(self):

        return {
            "reg_id": self.reg_id,
            "participant_id": self.participant_id,
            "event_id": self.event_id,
            "fee": self.fee,
            "status": self.status
        }


# ============================================================
# MAIN EVENTPRO CLASS
# ============================================================

class EventPro:

    def __init__(self):

        self.events = []
        self.participants = []
        self.registrations = []

    # ---------------- LOADING DATA ----------------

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

        print(
            f"\nLoaded {len(self.events)} events, "
            f"{len(self.participants)} participants, "
            f"{len(self.registrations)} registrations."
        )

    # ---------------- SAVING DATA ----------------

    def save_all(self):

        with open(EVENT_FILE, "w", newline="") as f:

            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "event_id", "name", "date",
                    "venue", "category", "capacity"
                ]
            )

            writer.writeheader()
            writer.writerows(rows_of(self.events))

        with open(PARTICIPANT_FILE, "w", newline="") as f:

            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "participant_id", "name", "contact"
                ]
            )

            writer.writeheader()
            writer.writerows(rows_of(self.participants))

        with open(REGISTRATION_FILE, "w") as f:

            json.dump(
                list(map(lambda r: r.to_dict(),
                         self.registrations)),
                f,
                indent=4
            )

    # ---------------- HELPER METHODS ----------------

    def find_event(self, event_id):

        return find_recursive(
            self.events,
            event_id,
            lambda e: e.event_id
        )

    def find_participant(self, participant_id):

        return find_recursive(
            self.participants,
            participant_id,
            lambda p: p.participant_id
        )

    def count_registered(self, event_id):

        active = filter(
            lambda r: r.status == "Registered"
            and r.event_id == event_id,
            self.registrations
        )

        return len(list(active))

    def total_registered(self):

        return len(list(filter(
            lambda r: r.status == "Registered",
            self.registrations
        )))

    def print_event(self, e):

        seats_left = (
            e.capacity - self.count_registered(e.event_id)
        )

        print(
            f"{e.event_id} | {e.name} | {e.date} | "
            f"{e.venue} | {e.category} | "
            f"Capacity: {e.capacity} | "
            f"Seats left: {seats_left}"
        )

    def registrations_for(self, event_id):

        for r in self.registrations:

            if (r.event_id == event_id and
                    r.status == "Registered"):

                yield r

    # ========================================================
    # A. EVENT MANAGEMENT
    # ========================================================

    @auto_save
    def add_event(self):

        event_id = input("Event ID: ")

        if self.find_event(event_id) is not None:
            print("Event ID already exists.")
            return

        name = input("Event name: ")
        date = ask_valid_date("Date (DD-MM-YYYY): ")
        venue = input("Venue: ")
        category = input("Category: ")
        capacity = ask_integer("Maximum capacity: ", 1)

        self.events.append(
            Event(
                event_id, name, date,
                venue, category, capacity
            )
        )

        print("Event added successfully.")

    def show_all_events(self):

        if len(self.events) == 0:
            print("No events yet.")
            return

        for_each(self.events, self.print_event)

    def search_events(self):

        term = input("Enter event ID or name: ").lower()

        found = list(filter(
            lambda e: term == e.event_id.lower()
            or term in e.name.lower(),
            self.events
        ))

        if len(found) == 0:
            print("No matching event.")

        for_each(found, self.print_event)

    @auto_save
    def update_event(self):

        event = self.find_event(
            input("Event ID to update: ")
        )

        if event is None:
            print("Event not found.")
            return

        print("Press Enter to retain the existing value.")

        new_name = input(f"Name [{event.name}]: ")

        if new_name:
            event.name = new_name

        new_date = input(f"Date [{event.date}]: ")

        while new_date != "" and not is_valid_date(new_date):

            print("Invalid date.")
            new_date = input(f"Date [{event.date}]: ")

        if new_date:
            event.date = new_date

        new_venue = input(f"Venue [{event.venue}]: ")

        if new_venue:
            event.venue = new_venue

        new_category = input(f"Category [{event.category}]: ")

        if new_category:
            event.category = new_category

        new_capacity = input(f"Capacity [{event.capacity}]: ")

        if new_capacity:

            try:
                capacity = int(new_capacity)

                if capacity < self.count_registered(event.event_id):
                    print("Capacity cannot be below current registrations.")
                    return

                if capacity <= 0:
                    print("Capacity must be positive.")
                    return

                event.capacity = capacity

            except ValueError:
                print("Invalid capacity.")
                return

        print("Event updated.")

    @auto_save
    def delete_event(self):

        event = self.find_event(
            input("Event ID to delete: ")
        )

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

        upcoming = list(filter(
            lambda e: date_key(e.date) >= date_key(today),
            self.events
        ))

        upcoming.sort(key=lambda e: date_key(e.date))

        if len(upcoming) == 0:
            print("No upcoming events.")
            return

        for_each(upcoming, self.print_event)

    # ========================================================
    # B. PARTICIPANT REGISTRATION
    # ========================================================

    @auto_save
    def add_participant(self):

        participant_id = input("Participant ID: ")

        if self.find_participant(participant_id) is not None:
            print("Participant ID already exists.")
            return

        name = input("Name: ")
        contact = input("Contact number: ")

        self.participants.append(
            Participant(participant_id, name, contact)
        )

        print("Participant added.")

    @auto_save
    def register_for_event(self):

        participant_id = input("Participant ID: ")

        if self.find_participant(participant_id) is None:
            print("Participant not found. Add them first.")
            return

        event_id = input("Event ID: ")
        event = self.find_event(event_id)

        if event is None:
            print("Event not found.")
            return

        duplicate = list(filter(
            lambda r: r.participant_id == participant_id
            and r.event_id == event_id
            and r.status == "Registered",
            self.registrations
        ))

        if len(duplicate) > 0:
            print("Already registered for this event.")
            return

        if self.count_registered(event_id) >= event.capacity:
            print("Sorry, this event is full.")
            return

        reg_id = "R" + str(len(self.registrations) + 1)

        self.registrations.append(
            Registration(
                reg_id, participant_id,
                event_id, FEE, "Registered"
            )
        )

        print(f"Registration successful. ID: {reg_id}")

    @auto_save
    def cancel_registration(self):

        reg = find_recursive(
            self.registrations,
            input("Registration ID to cancel: "),
            lambda r: r.reg_id
        )

        if reg is None or reg.status != "Registered":
            print("No active registration found.")
            return

        reg.status = "Cancelled"

        print("Registration cancelled.")

    def show_event_participants(self):

        event_id = input("Event ID: ")
        found = False

        for r in self.registrations_for(event_id):

            person = self.find_participant(r.participant_id)

            if person is not None:
                print(
                    f"{r.reg_id} | {person.name} | "
                    f"{person.contact}"
                )
                found = True

        if not found:
            print("No registrations for this event.")

    # ========================================================
    # C. EVENT ANALYTICS
    # ========================================================

    def top_3_events(self):

        ranked = sorted(
            self.events,
            key=lambda e: self.count_registered(e.event_id),
            reverse=True
        )[:3]

        if not ranked:
            print("No events available.")
            return

        for e in ranked:

            print(
                f"{e.name} with "
                f"{self.count_registered(e.event_id)} registrations"
            )

    def total_revenue(self):

        revenue = sum(
            r.fee for r in self.registrations
            if r.status == "Registered"
        )

        print(f"Total registration revenue: Rs. {revenue}")

    def max_participation(self):

        counts = list(map(
            lambda e: self.count_registered(e.event_id),
            self.events
        ))

        if len(counts) == 0 or max(counts) == 0:
            print("No registrations yet.")
            return

        best = max(counts)

        top = filter(
            lambda e: self.count_registered(e.event_id) == best,
            self.events
        )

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

            totals[e.category] = (
                totals.get(e.category, 0)
                + self.count_registered(e.event_id)
            )

        if len(totals) == 0:
            print("No events yet.")
            return

        for category, count in totals.items():

            print(f"{category}: {count} registrations")

    def low_registration_events(self):

        is_low = make_low_checker(LOW_LIMIT)

        low = list(filter(
            lambda e: is_low(self.count_registered(e.event_id)),
            self.events
        ))

        if len(low) == 0:
            print("No events with low registration.")
            return

        for_each(low, self.print_event)

    # ========================================================
    # D. MATPLOTLIB GRAPHICAL ANALYTICS
    # ========================================================

    def plot_analytics(self):

        if len(self.events) == 0:
            print("No events available to generate graphs.")
            return

        event_names = [e.name for e in self.events]

        registrations = [
            self.count_registered(e.event_id)
            for e in self.events
        ]

        revenue = [
            sum(
                r.fee for r in self.registrations
                if r.event_id == e.event_id
                and r.status == "Registered"
            )
            for e in self.events
        ]

        utilization = [
            (count / e.capacity * 100)
            if e.capacity > 0 else 0
            for e, count in zip(self.events, registrations)
        ]

        category_totals = {}

        for e in self.events:

            category_totals[e.category] = (
                category_totals.get(e.category, 0)
                + self.count_registered(e.event_id)
            )

        categories = list(category_totals.keys())
        category_counts = list(category_totals.values())

        # Create graphical dashboard
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        fig.suptitle(
            "EVENTPRO - ANALYTICS DASHBOARD",
            fontsize=18,
            fontweight="bold"
        )

        # GRAPH 1: EVENT-WISE REGISTRATIONS

        bars = axes[0, 0].bar(
            event_names,
            registrations
        )

        axes[0, 0].set_title("Event-wise Registrations")
        axes[0, 0].set_ylabel("Participants")
        axes[0, 0].tick_params(axis="x", rotation=35)
        axes[0, 0].bar_label(bars)

        # GRAPH 2: CATEGORY-WISE PARTICIPATION

        if sum(category_counts) > 0:

            axes[0, 1].pie(
                category_counts,
                labels=categories,
                autopct="%1.1f%%",
                startangle=90
            )

        else:

            axes[0, 1].text(
                0.5, 0.5,
                "No registrations yet",
                ha="center",
                va="center"
            )

        axes[0, 1].set_title("Category-wise Participation")

        # GRAPH 3: EVENT-WISE REVENUE

        bars = axes[1, 0].barh(
            event_names,
            revenue
        )

        axes[1, 0].set_title("Revenue per Event")
        axes[1, 0].set_xlabel("Revenue (Rs.)")
        axes[1, 0].bar_label(bars, fmt="Rs. %d")

        # GRAPH 4: CAPACITY UTILIZATION

        bars = axes[1, 1].bar(
            event_names,
            utilization
        )

        axes[1, 1].set_title("Capacity Utilization")
        axes[1, 1].set_ylabel("Capacity Filled (%)")
        axes[1, 1].set_ylim(0, 105)
        axes[1, 1].tick_params(axis="x", rotation=35)
        axes[1, 1].bar_label(
            bars,
            labels=[f"{v:.1f}%" for v in utilization]
        )

        plt.tight_layout(rect=[0, 0, 1, 0.95])

        # Save graph as an image
        plt.savefig(
            GRAPH_FILE,
            dpi=300,
            bbox_inches="tight"
        )

        print(f"Graphical dashboard saved as {GRAPH_FILE}")

        plt.show()
        plt.close(fig)

    # ========================================================
    # E. REPORT GENERATION
    # ========================================================

    def report_lines(self):

        yield "EVENT SUMMARY REPORT"
        yield "===================="

        yield f"Total events: {len(self.events)}"
        yield f"Total participants: {len(self.participants)}"
        yield f"Total registrations: {self.total_registered()}"

        revenue = sum(
            r.fee for r in self.registrations
            if r.status == "Registered"
        )

        yield f"Total revenue: Rs. {revenue}"
        yield ""

        for e in self.events:

            count = self.count_registered(e.event_id)

            yield (
                f"{e.name} ({e.date}, {e.venue}): "
                f"{count} registered, Rs. {count * FEE}"
            )

    def write_report(self):

        with open(REPORT_FILE, "w") as f:

            for line in self.report_lines():
                f.write(line + "\n")

        print(f"Report saved to {REPORT_FILE}")

        self.plot_analytics()

    # ========================================================
    # F. MAIN MENU
    # ========================================================

    def run(self):

        self.load_all()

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
            "18": self.plot_analytics

        }

        while True:

            print(MENU_TEXT)

            choice = input("Choose an option: ")

            if choice == "0":

                self.save_all()

                print("Data saved. Goodbye!")
                break

            elif choice in actions:

                actions[choice]()

            else:

                print("Invalid option. Try again.")


# ---------------- PROGRAM EXECUTION ----------------

if __name__ == "__main__":

    app = EventPro()
    app.run()
