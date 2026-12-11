export type Role = "patient" | "doctor" | "owner" | "receptionist" | "pharmacist" | "lab_staff";

export interface User {
  id: number;
  full_name: string;
  email: string;
  phone: string | null;
  role: Role;
  hospital_id: number;
  is_active: boolean;
}
