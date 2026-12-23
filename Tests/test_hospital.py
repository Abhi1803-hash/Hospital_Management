import unittest
from hospital.service import Hospital

SLOT = "2099-06-12 10:30"


class HospitalTests(unittest.TestCase):
    def setUp(self):
        self.h = Hospital()
        self.addCleanup(self.h.close)
        self.p = self.h.add_patient("Asha", 21)
        self.d = self.h.add_doctor("Dev", "ENT")

    def test_search(self):
        self.assertEqual(self.h.directory("ASH")[0].name, "Asha")

    def test_invalid_registration(self):
        with self.assertRaises(ValueError):
            self.h.add_patient("Asha", -1)
        with self.assertRaises(ValueError):
            self.h.add_doctor(" ", "ENT")

    def test_unknown_patient(self):
        with self.assertRaises(ValueError):
            self.h.book(99, self.d, SLOT)

    def test_invalid_times(self):
        for slot in ("bad", "2000-01-01 09:00", "2099-06-12 10:15"):
            with self.assertRaises(ValueError):
                self.h.book(self.p, self.d, slot)

    def test_doctor_conflict(self):
        self.h.book(self.p, self.d, SLOT)
        other = self.h.add_patient("Jay", 25)
        with self.assertRaises(ValueError):
            self.h.book(other, self.d, SLOT)

    def test_patient_conflict(self):
        self.h.book(self.p, self.d, SLOT)
        other = self.h.add_doctor("Riya", "Dental")
        with self.assertRaises(ValueError):
            self.h.book(self.p, other, SLOT)

    def test_cancel_and_rebook(self):
        visit = self.h.book(self.p, self.d, SLOT)
        self.h.cancel(visit)
        self.assertEqual(self.h.appointments(), [])
        self.h.book(self.p, self.d, SLOT)
        self.assertEqual(self.h.appointments()[0].doctor.name, "Dev")
