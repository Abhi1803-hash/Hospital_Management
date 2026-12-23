from pathlib import Path
from hospital.service import Hospital


def number(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        raise ValueError("Enter a whole number.") from None


def show(records):
    if not records:
        print("No matching records.")
    for item in records:
        print(item.summary())


def run(hospital):
    while True:
        print("""
Hospital Management | Demo
1  Register patient      2  Add doctor
3  Directory / search    4  Book appointment
5  List appointments     6  Cancel appointment
0  Exit""")
        choice = input("Choose an option > ").strip()
        try:
            if choice == "0":
                return
            elif choice == "1":
                pid = hospital.add_patient(input("Patient name: "), number("Age: "))
                print(f"Registered patient #{pid}")
            elif choice == "2":
                did = hospital.add_doctor(input("Doctor name: "), input("Specialty: "))
                print(f"Added doctor #{did}")
            elif choice == "3":
                show(hospital.directory(input("Name (Enter for all): ")))
            elif choice == "4":
                vid = hospital.book(number("Patient ID: "), number("Doctor ID: "),
                                    input("Local time (YYYY-MM-DD HH:00 or HH:30): "))
                print(f"Booked visit #{vid}")
            elif choice == "5":
                show(hospital.appointments())
            elif choice == "6":
                vid = number("Visit ID: ")
                if input(f"Cancel visit #{vid}? [y/N] ").strip().lower() == "y":
                    hospital.cancel(vid)
                    print("Visit cancelled.")
            else:
                print("Choose a number from 0 to 6.")
        except (ValueError, OverflowError) as error:
            print("Error:", error)


if __name__ == "__main__":
    app = Hospital(Path(__file__).with_name("hospital.db"))
    try:
        run(app)
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        app.close()
