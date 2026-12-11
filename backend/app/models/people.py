"""Profiles attached to a login: patients, doctors, staff."""
from datetime import date
from typing import Optional

from sqlalchemy import JSON, Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import Gender, check_in
from app.models.mixins import TimestampMixin


class Patient(Base, TimestampMixin):
    """user_id is NULL for dependents (children/elderly) managed by a guardian patient."""
    __tablename__ = "patients"
    __table_args__ = (check_in("gender", Gender, "gender_valid"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id", ondelete="RESTRICT"), index=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), unique=True)
    guardian_patient_id: Mapped[Optional[int]] = mapped_column(ForeignKey("patients.id", ondelete="SET NULL"))
    mrn: Mapped[Optional[str]] = mapped_column(String(30), unique=True)  # medical record number
    full_name: Mapped[str] = mapped_column(String(150))
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date)
    gender: Mapped[Optional[str]] = mapped_column(String(10))
    blood_group: Mapped[Optional[str]] = mapped_column(String(5))
    phone: Mapped[Optional[str]] = mapped_column(String(20), index=True)
    address: Mapped[Optional[str]] = mapped_column(Text)
    emergency_contact_name: Mapped[Optional[str]] = mapped_column(String(150))
    emergency_contact_phone: Mapped[Optional[str]] = mapped_column(String(20))
    allergies: Mapped[Optional[str]] = mapped_column(Text)
    notification_preferences: Mapped[Optional[dict]] = mapped_column(JSON)
    # e.g. {"email": true, "sms": true, "whatsapp": false, "push": true, "in_app": true}


class Doctor(Base, TimestampMixin):
    __tablename__ = "doctors"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"), index=True)
    specialization: Mapped[Optional[str]] = mapped_column(String(150))
    qualification: Mapped[Optional[str]] = mapped_column(String(200))
    medical_registration_no: Mapped[Optional[str]] = mapped_column(String(50))
    consultation_fee: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))


class Staff(Base, TimestampMixin):
    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"))
    employee_code: Mapped[Optional[str]] = mapped_column(String(30), unique=True)
    designation: Mapped[Optional[str]] = mapped_column(String(100))
    joined_on: Mapped[Optional[date]] = mapped_column(Date)
