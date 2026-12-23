from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Person(ABC):
    id: int
    name: str

    @abstractmethod
    def summary(self):
        """Return a line for the directory."""


@dataclass(frozen=True)
class Patient(Person):
    age: int

    def summary(self):
        return f"Patient #{self.id} | {self.name} | Age {self.age}"


@dataclass(frozen=True)
class Doctor(Person):
    specialty: str

    def summary(self):
        return f"Doctor #{self.id} | Dr. {self.name} | {self.specialty}"


@dataclass(frozen=True)
class Appointment:
    id: int
    patient: Patient
    doctor: Doctor
    slot: str

    def summary(self):
        return (f"Visit #{self.id} | {self.slot} | {self.patient.name} "
                f"(#{self.patient.id}) with Dr. {self.doctor.name} "
                f"(#{self.doctor.id})")
