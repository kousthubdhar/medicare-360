from datetime import datetime, time
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, Time, text, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import AppointmentStatus, check_in
from app.models.mixins import TimestampMixin


class DoctorAvailability(Base):
    """Weekly recurring working window. day_of_week: 0=Monday ... 6=Sunday."""
    __tablename__ = "doctor_availability"
    __table_args__ = (
        CheckConstraint("day_of_week BETWEEN 0 AND 6", name="day_valid"),
        CheckConstraint("end_time > start_time", name="time_window_valid"),
        CheckConstraint("slot_minutes > 0", name="slot_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id", ondelete="CASCADE"), index=True)
    day_of_week: Mapped[int]
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    slot_minutes: Mapped[int] = mapped_column(default=15, server_default="15")
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())


class Appointment(Base, TimestampMixin):
    __tablename__ = "appointments"
    __table_args__ = (
        check_in("status", AppointmentStatus, "status_valid"),
        Index("ix_appointments_doctor_start", "doctor_id", "scheduled_start"),
        # A doctor cannot have two live appointments at the same start time.
        Index(
            "uq_appointments_doctor_slot", "doctor_id", "scheduled_start", unique=True,
            postgresql_where=text("status <> 'cancelled'"),
            sqlite_where=text("status <> 'cancelled'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id", ondelete="RESTRICT"), index=True)
    branch_id: Mapped[Optional[int]] = mapped_column(ForeignKey("branches.id", ondelete="SET NULL"))
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="RESTRICT"), index=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("doctors.id", ondelete="RESTRICT"))
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"))
    scheduled_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    scheduled_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default=AppointmentStatus.SCHEDULED.value,
                                        server_default=AppointmentStatus.SCHEDULED.value, index=True)
    token_number: Mapped[Optional[int]]
    reason: Mapped[Optional[str]] = mapped_column(Text)
    cancelled_reason: Mapped[Optional[str]] = mapped_column(Text)
    booked_by_user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
