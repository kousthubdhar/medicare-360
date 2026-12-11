"""Development seed data. NEVER run in production (it creates accounts with a known password).

    python seed_dev.py
"""
from sqlalchemy import select

from app.core.security import hash_password
from app.db.init_data import seed_roles
from app.db.session import SessionLocal
from app.models import Branch, Department, Hospital, Role, User
from app.models.enums import RoleName

DEV_PASSWORD = "Medicare@123"

DEV_USERS = [
    ("owner@medicare360-demo.com", "Olivia Owner", RoleName.OWNER),
    ("doctor@medicare360-demo.com", "Dr. Arjun Rao", RoleName.DOCTOR),
    ("reception@medicare360-demo.com", "Rita Receptionist", RoleName.RECEPTIONIST),
    ("pharmacy@medicare360-demo.com", "Paul Pharmacist", RoleName.PHARMACIST),
    ("lab@medicare360-demo.com", "Leena Lab", RoleName.LAB_STAFF),
]
DEPARTMENTS = ["General Medicine", "Pediatrics", "Orthopedics", "Cardiology", "Gynecology", "Dermatology"]


def main() -> None:
    db = SessionLocal()
    try:
        seed_roles(db)
        hospital = db.scalar(select(Hospital).where(Hospital.name == "Medicare 360 Demo Hospital"))
        if hospital is None:
            hospital = Hospital(name="Medicare 360 Demo Hospital", registration_number="DEMO-0001",
                                address="Bengaluru, Karnataka", phone="0000000000")
            db.add(hospital)
            db.flush()
            db.add(Branch(hospital_id=hospital.id, name="Main Branch"))
            for name in DEPARTMENTS:
                db.add(Department(hospital_id=hospital.id, name=name))
        roles = {r.name: r.id for r in db.scalars(select(Role))}
        for email, name, role in DEV_USERS:
            if not db.scalar(select(User.id).where(User.email == email)):
                db.add(User(hospital_id=hospital.id, role_id=roles[role.value], email=email,
                            full_name=name, password_hash=hash_password(DEV_PASSWORD)))
        db.commit()
        print(f"Seeded. Log in with any of the dev accounts, password: {DEV_PASSWORD}")
        for email, _, role in DEV_USERS:
            print(f"  {role.value:<13} {email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
