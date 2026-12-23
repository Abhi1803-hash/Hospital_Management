import sqlite3
from datetime import datetime

from .models import Patient, Doctor, Appointment


def required(value):
    value = value.strip()
    if not value:
        raise ValueError("Please fill in all fields.")
    return value


class Hospital:
    """Manage registration and scheduling through a single database connection."""

    def __init__(self, path=":memory:"):
        self.__db = sqlite3.connect(path)
        self.__db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, specialty TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS visits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient INTEGER NOT NULL REFERENCES patients(id),
                doctor INTEGER NOT NULL REFERENCES doctors(id),
                slot TEXT NOT NULL,
                UNIQUE(patient, slot), UNIQUE(doctor, slot)
            );
        """)

    def close(self):
        self.__db.close()

    def add_patient(self, name, age):
        if type(age) is not int or not 0 <= age <= 130:
            raise ValueError("Age must be a whole number from 0 to 130.")
        with self.__db:
            return self.__db.execute(
                "INSERT INTO patients(name, age) VALUES (?, ?)", (required(name), age)
            ).lastrowid

    def add_doctor(self, name, specialty):
        with self.__db:
            return self.__db.execute(
                "INSERT INTO doctors(name, specialty) VALUES (?, ?)",
                (required(name), required(specialty))
            ).lastrowid

    def directory(self, query=""):
        people = [Patient(*row) for row in self.__db.execute("SELECT * FROM patients")]
        people.extend(Doctor(*row) for row in self.__db.execute("SELECT * FROM doctors"))
        return [p for p in people if query.strip().casefold() in p.name.casefold()]

    def book(self, patient_id, doctor_id, slot):
        try:
            start = datetime.strptime(slot.strip(), "%Y-%m-%d %H:%M")
        except ValueError:
            raise ValueError("Use YYYY-MM-DD HH:MM in 24-hour time.") from None
        if start.minute not in (0, 30) or start <= datetime.now():
            raise ValueError("Choose a future time on the hour or half hour.")
        try:
            with self.__db:
                return self.__db.execute(
                    "INSERT INTO visits(patient, doctor, slot) VALUES (?, ?, ?)",
                    (patient_id, doctor_id, start.isoformat(sep=" ", timespec="minutes"))
                ).lastrowid
        except sqlite3.IntegrityError as error:
            if "FOREIGN KEY" in str(error):
                raise ValueError("Check the patient and doctor IDs.") from None
            raise ValueError("The doctor or patient already has a visit then.") from None

    def appointments(self):
        rows = self.__db.execute("""
            SELECT v.id, p.id, p.name, p.age, d.id, d.name, d.specialty, v.slot
            FROM visits v JOIN patients p ON p.id = v.patient
            JOIN doctors d ON d.id = v.doctor ORDER BY v.slot, v.id
        """)
        return [Appointment(r[0], Patient(*r[1:4]), Doctor(*r[4:7]), r[7]) for r in rows]

    def cancel(self, visit_id):
        with self.__db:
            if not self.__db.execute("DELETE FROM visits WHERE id = ?", (visit_id,)).rowcount:
                raise ValueError("Visit ID not found.")
