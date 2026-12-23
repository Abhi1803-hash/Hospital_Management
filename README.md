# Hospital Management System

![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Standard library only](https://img.shields.io/badge/Dependencies-Standard%20library%20only-167653)

A Python command-line application for registering patients and doctors, searching a directory, and managing appointments. SQLite keeps bookings between sessions and prevents double bookings for both patients and doctors.

[Quick start](#quick-start) · [Example session](#example-session) · [Design](#design) · [Testing](#testing)

> [!IMPORTANT]
> Use fictional records only. This educational project stores data locally without authentication or encryption.

## Quick start

Use Python 3.9 or later with SQLite support. All dependencies are included in a standard Python installation.

Download and extract the repository, then open a terminal in the folder containing `main.py`.

**Windows**

```powershell
py main.py
```

**macOS and Linux**

```bash
python3 main.py
```

If your Python 3 interpreter is available as `python`, you can also run `python main.py`.

The first run creates `hospital.db` beside `main.py`. The database starts empty, so register a patient and add a doctor before booking a visit.

## Example session

On a new database, choose **1** to register Asha, age 21. Choose **2** to add Dev with the specialty ENT. The first patient and first doctor each receive ID 1 because their IDs are assigned independently.

```text
Hospital Management | Demo
1  Register patient      2  Add doctor
3  Directory / search    4  Book appointment
5  List appointments     6  Cancel appointment
0  Exit
Choose an option > 4
Patient ID: 1
Doctor ID: 1
Local time (YYYY-MM-DD HH:00 or HH:30): 2099-06-12 10:30
Booked visit #1
```

Choose **5** to see the saved appointment.

```text
Visit #1 | 2099-06-12 10:30 | Asha (#1) with Dr. Dev (#1)
```

Try booking the same doctor at the same time for a second patient. The application rejects the booking and keeps the original visit.

## Menu reference

| Option | Action | Details |
| --- | --- | --- |
| 1 | Register patient | Enter a name and a whole-number age from 0 to 130. |
| 2 | Add doctor | Enter a name and specialty. The app adds the Dr. prefix when displaying the name. |
| 3 | Search directory | Enter part of a name, ignoring case, or press Enter to list everyone. |
| 4 | Book appointment | Enter the patient ID, doctor ID and a future local time. |
| 5 | List appointments | View visits in chronological order with their IDs. |
| 6 | Cancel appointment | Enter the visit ID and confirm with `y`. Cancellation permanently removes the visit and frees the slot. |
| 0 | Exit | Close the database and return to the terminal. |

### Scheduling rules

- Each visit occupies a 30-minute slot starting on the hour or half hour.
- Enter local time in 24-hour format using `YYYY-MM-DD HH:MM`. The app uses the computer's clock and stores no time zone.
- A patient can see only one doctor per slot. A doctor can see only one patient per slot.
- Different patient–doctor pairs can book the same time. The app does not model working hours or holidays.

## Design

The terminal handles input and output. The `Hospital` class validates registrations and bookings, while SQLite enforces relationships and scheduling constraints.

```mermaid
classDiagram
    class Person {
        <<abstract>>
        +int id
        +str name
        +summary()
    }
    class Patient {
        +int age
        +summary()
    }
    class Doctor {
        +str specialty
        +summary()
    }
    class Appointment {
        +int id
        +str slot
        +summary()
    }
    Person <|-- Patient
    Person <|-- Doctor
    Appointment "*" --> "1" Patient
    Appointment "*" --> "1" Doctor
    Hospital ..> Appointment : schedules
    Hospital ..> Person : lists
```

### Object-oriented programming

| Concept | Implementation |
| --- | --- |
| Abstraction | `Person` defines an abstract `summary()` method for directory entries. |
| Inheritance | `Patient` and `Doctor` inherit `id` and `name` from `Person`. |
| Polymorphism | `show()` calls `summary()` on each record. Each class controls its own display format. |
| Encapsulation | `Hospital` keeps its database connection private and exposes methods such as `book()` and `cancel()`. |

### Repository layout

| Path | Responsibility |
| --- | --- |
| [main.py](main.py) | Interactive menu, input handling and output |
| [hospital/models.py](hospital/models.py) | Immutable person and appointment models |
| [hospital/service.py](hospital/service.py) | Registration, search, booking, cancellation and database setup |
| [tests/test_hospital.py](tests/test_hospital.py) | Automated tests for validation and scheduling |

### Data storage

The `visits` table references `patients` and `doctors` by ID. Two unique constraints, `(patient, slot)` and `(doctor, slot)`, enforce the booking rules even when two bookings use different visit IDs.

To start a fresh demo, exit the application and move `hospital.db` to a backup folder. The next launch creates an empty database.

## Testing

Run the test suite from the repository root using the same Python interpreter you used to start the application.

```bash
python -m unittest discover -v
```

The seven tests cover name search, invalid registrations, unknown patient IDs, invalid appointment times, doctor conflicts, patient conflicts, and rebooking after cancellation. Each test uses a separate in-memory database and leaves local demo records untouched.

## Contributing

Keep terminal prompts in `main.py` and scheduling rules in `hospital/service.py`. When changing a booking rule, add a test for both an accepted and a rejected booking.

Before committing, add these entries to the root `.gitignore` to keep local records and Python cache files out of version control.

```gitignore
hospital.db
hospital.db-*
__pycache__/
*.py[cod]
.venv/
```
