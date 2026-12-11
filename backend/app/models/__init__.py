"""Importing every model here registers it on Base.metadata (needed by Alembic & create_all)."""
from app.models.audit import AuditLog
from app.models.auth import ConsentRecord, RefreshToken, Role, User
from app.models.billing import Expense, Invoice, InvoiceItem, Payment, Refund
from app.models.clinical import Consultation, MedicalRecord, Prescription, PrescriptionItem
from app.models.lab import LabReport, LabTest
from app.models.notifications import Notification, NotificationLog
from app.models.people import Doctor, Patient, Staff
from app.models.pharmacy import PharmacyInventory, Supplier
from app.models.scheduling import Appointment, DoctorAvailability
from app.models.tenancy import Branch, Department, Hospital

__all__ = [
    "AuditLog", "ConsentRecord", "RefreshToken", "Role", "User", "Expense", "Invoice", "InvoiceItem",
    "Payment", "Refund", "Consultation", "MedicalRecord", "Prescription", "PrescriptionItem",
    "LabReport", "LabTest", "Notification", "NotificationLog", "Doctor", "Patient", "Staff",
    "PharmacyInventory", "Supplier", "Appointment", "DoctorAvailability", "Branch", "Department", "Hospital",
]
