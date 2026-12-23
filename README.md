# EventPro – Event Registration & Management System

**Course Code:** UE26CS151A  
**Problem Statement:** 6  
**Project Type:** Python-based Console Application

## 1. Project Overview

EventPro is an Event Registration and Management System developed using Python. It allows users to manage events, maintain participant records, register participants for events, track registrations and generate analytical reports.

The application uses CSV and JSON files for persistent data storage.

## 2. Features

### Event Management
- Add new events
- Display all available events
- Search events by ID or name
- Update event information
- Delete events
- Display upcoming events

### Participant Management
- Add new participants
- Register participants for events
- Cancel registrations
- Display participants registered for a particular event

### Event Analytics
- Identify the top three popular events
- Calculate total registration revenue
- Find events with maximum participation
- Calculate average registrations per event
- Display category-wise participation
- Identify events with low registration

### Report Generation
- Generate an event summary report
- Calculate total registrations and revenue
- Display event-wise registration information

## 3. Technologies Used

- Python 3
- CSV
- JSON
- File Handling

## 4. Python Concepts Implemented

- Object-Oriented Programming (OOP)
- Classes and Objects
- Decorators
- Closures
- Recursion
- Lambda Functions
- Map and Filter
- Generators
- Callbacks
- File Handling
- List Operations
- Dictionaries

## 5. Data Storage

The application maintains three primary data files:

| File | Purpose |
|---|---|
| events.csv | Stores event details |
| participants.csv | Stores participant information |
| registrations.json | Stores registration records |

Generated reports are stored in event_report.txt.

## 6. Registration Details

- Registration fee: Rs. 500 per participant
- Low registration threshold: Fewer than 5 registrations
- Event capacity is checked before registration.
- Duplicate active registrations are prevented.
- Cancelled registrations are retained in the records.

## 7. Installation and Execution

### Step 1: Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
```

### Step 2: Open the project directory

```bash
cd EventPro-PS6
```

### Step 3: Run the application

```bash
python eventpro.py
```

No third-party Python packages are required for the original console version.

## 8. Project Structure

```text
EventPro-PS6/
│
├── eventpro.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── screenshots/
│
└── sample_data/
    ├── events.csv
    ├── participants.csv
    └── registrations.json
```

## 9. Academic Information

Course: UE26CS151A  
Problem Statement: 6  
Project: EventPro – Event Registration & Management System

## 10. Authors

1. Darshan C
2. Sarvesh
3. Bhargav
4. Daivik Sai
