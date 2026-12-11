import type { Role } from "../types";

export interface NavItem {
  label: string;
  to: string; // path relative to the role's base path ("" = dashboard home)
  phase: number; // which build phase delivers this page
}

/** URL prefix for each role's area of the app. */
export const ROLE_BASE: Record<Role, string> = {
  patient: "/patient",
  doctor: "/doctor",
  owner: "/owner",
  receptionist: "/reception",
  pharmacist: "/pharmacy",
  lab_staff: "/lab",
};

export const ROLE_LABEL: Record<Role, string> = {
  patient: "Patient",
  doctor: "Doctor",
  owner: "Hospital Owner",
  receptionist: "Receptionist",
  pharmacist: "Pharmacist",
  lab_staff: "Lab Staff",
};

/** Every role has its OWN navigation. */
export const NAVIGATION: Record<Role, NavItem[]> = {
  patient: [
    { label: "Dashboard", to: "", phase: 1 },
    { label: "My Profile", to: "profile", phase: 2 },
    { label: "Book Appointment", to: "book", phase: 2 },
    { label: "My Appointments", to: "appointments", phase: 2 },
    { label: "Prescriptions", to: "prescriptions", phase: 2 },
    { label: "Reports", to: "reports", phase: 2 },
    { label: "Billing", to: "billing", phase: 3 },
    { label: "Family", to: "family", phase: 2 },
    { label: "Notifications", to: "notifications", phase: 4 },
  ],
  doctor: [
    { label: "Dashboard", to: "", phase: 1 },
    { label: "Today's Appointments", to: "today", phase: 2 },
    { label: "OPD Queue", to: "opd", phase: 3 },
    { label: "Patients", to: "patients", phase: 2 },
    { label: "Lab Requests", to: "lab", phase: 5 },
    { label: "Availability", to: "availability", phase: 2 },
    { label: "Profile", to: "profile", phase: 2 },
  ],
  owner: [
    { label: "Dashboard", to: "", phase: 1 },
    { label: "Users & Staff Accounts", to: "users", phase: 1 },
    { label: "Analytics", to: "analytics", phase: 4 },
    { label: "Financial Reports", to: "reports", phase: 4 },
    { label: "Expenses", to: "expenses", phase: 4 },
    { label: "Staff Management", to: "staff", phase: 5 },
    { label: "Audit Logs", to: "audit", phase: 4 },
  ],
  receptionist: [
    { label: "Dashboard", to: "", phase: 1 },
    { label: "Register Patient", to: "register", phase: 3 },
    { label: "Check-in & Tokens", to: "checkin", phase: 3 },
    { label: "Queue", to: "queue", phase: 3 },
    { label: "Appointments", to: "appointments", phase: 2 },
    { label: "Billing", to: "billing", phase: 3 },
  ],
  pharmacist: [
    { label: "Dashboard", to: "", phase: 1 },
    { label: "Inventory", to: "inventory", phase: 5 },
    { label: "Prescriptions", to: "prescriptions", phase: 5 },
    { label: "Sales", to: "sales", phase: 5 },
    { label: "Suppliers", to: "suppliers", phase: 5 },
  ],
  lab_staff: [
    { label: "Dashboard", to: "", phase: 1 },
    { label: "Test Requests", to: "requests", phase: 5 },
    { label: "Samples", to: "samples", phase: 5 },
    { label: "Results & Reports", to: "results", phase: 5 },
  ],
};
