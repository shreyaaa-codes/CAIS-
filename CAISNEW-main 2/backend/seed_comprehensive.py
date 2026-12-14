"""
seed_comprehensive.py
━━━━━━━━━━━━━━━━━━━━━
Complete database seeding with all departments, department heads,
campus infrastructure, academic branches, and sample complaints.

Resets the database and seeds fresh data. Run:
  python seed_comprehensive.py

Creates:
  - 1 Super Admin (org-wide access)
  - 7 Departments (Maintenance, Canteen + 5 academic branches)
  - 7 Department Heads (with login credentials)
  - 5 Academic Branches (AIDS, CSE, AIML, IT, IoT)
  - ~60 Campus Locations (all floors, rooms, labs, washrooms)
  - 20 Sample Complaints auto-assigned to correct departments

DEPARTMENT HEAD CREDENTIALS:
  Maintenance: maintenance_head@gst.sies.edu.in / maintenance123
  Canteen:     canteen_head@gst.sies.edu.in / canteen123
  AIDS:        aids_head@gst.sies.edu.in / aids123
  CSE:         cse_head@gst.sies.edu.in / cse123
  AIML:        aiml_head@gst.sies.edu.in / aiml123
  IT:          it_head@gst.sies.edu.in / it123
  IoT:         iot_head@gst.sies.edu.in / iot123
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timedelta, date
import random
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.database import Base, DATABASE_URL
from models.user import UserORM
from models.department import DepartmentORM, DepartmentAdminORM
from models.complaint import ComplaintORM
from models.location import LocationORM
from models.branch import BranchORM, AcademicBranchDeptORM
from models.audit_log import AuditLogORM
from services.auth_service import hash_password

# ── Super Admin ────────────────────────────────────────────────────────────────
SUPER_ADMIN = {
    "user_id":   "admin-001",
    "full_name": "System Administrator",
    "email":     "admin@gst.sies.edu.in",
    "password":  "admin123",
}

# ── 7 Departments ──────────────────────────────────────────────────────────────
DEPARTMENTS = [
    {"name": "Maintenance",  "location": "Campus Wide"},
    {"name": "Canteen",      "location": "Ground Floor - Canteen"},
    {"name": "AIDS",         "location": "Fourth Floor"},
    {"name": "CSE",          "location": "First Floor"},
    {"name": "AIML",         "location": "Fourth Floor"},
    {"name": "IT",           "location": "Second Floor"},
    {"name": "IoT",          "location": "Third Floor"},
]

# ── 7 Department Heads ─────────────────────────────────────────────────────────
DEPARTMENT_HEADS = [
    {"user_id": "dhead_maintenance", "full_name": "Maintenance Head", "email": "maintenance_head@gst.sies.edu.in", "password": "maintenance123", "dept": "Maintenance"},
    {"user_id": "dhead_canteen",     "full_name": "Canteen Head",     "email": "canteen_head@gst.sies.edu.in",     "password": "canteen123",      "dept": "Canteen"},
    {"user_id": "dhead_aids",        "full_name": "AIDS Head",        "email": "aids_head@gst.sies.edu.in",        "password": "aids123",          "dept": "AIDS"},
    {"user_id": "dhead_cse",         "full_name": "CSE Head",         "email": "cse_head@gst.sies.edu.in",         "password": "cse123",           "dept": "CSE"},
    {"user_id": "dhead_aiml",        "full_name": "AIML Head",        "email": "aiml_head@gst.sies.edu.in",        "password": "aiml123",          "dept": "AIML"},
    {"user_id": "dhead_it",          "full_name": "IT Head",          "email": "it_head@gst.sies.edu.in",          "password": "it123",            "dept": "IT"},
    {"user_id": "dhead_iot",         "full_name": "IoT Head",         "email": "iot_head@gst.sies.edu.in",         "password": "iot123",           "dept": "IoT"},
]

# ── 5 Academic Branches ────────────────────────────────────────────────────────
BRANCHES = [
    {"name": "AIDS", "description": "Artificial Intelligence and Data Science"},
    {"name": "CSE",  "description": "Computer Science and Engineering"},
    {"name": "AIML", "description": "Artificial Intelligence and Machine Learning"},
    {"name": "IT",   "description": "Information Technology"},
    {"name": "IoT",  "description": "Internet of Things"},
]

# ── Campus Locations ───────────────────────────────────────────────────────────
# (floor, room_name, facility_type, primary_branch)
LOCATIONS_DATA = [
    # Underground (-1) floor
    ("-1",      "GST Auditorium",       "Auditorium",   None),
    ("-1",      "Mechanical Workshop 1","Workshop",     None),
    ("-1",      "Mechanical Workshop 2","Workshop",     None),
    # Ground floor
    ("Ground",  "Admin Office",         "Office",       None),
    ("Ground",  "Seminar Hall",         "Seminar Hall", None),
    ("Ground",  "Sports Room",          "Sports Room",  None),
    ("Ground",  "Principal's Office",   "Office",       None),
    ("Ground",  "Washroom",             "Washroom",     None),
    ("Ground",  "Canteen",              "Canteen",      None),
    # First floor (CSE)
    ("1st",     "Classroom 101",        "Classroom",    "CSE"),
    ("1st",     "Classroom 102",        "Classroom",    "CSE"),
    ("1st",     "Classroom 103",        "Classroom",    "CSE"),
    ("1st",     "Classroom 104",        "Classroom",    "CSE"),
    ("1st",     "Classroom 111",        "Classroom",    "CSE"),
    ("1st",     "Lab 101",              "Lab",          "CSE"),
    ("1st",     "Lab 102",              "Lab",          "CSE"),
    ("1st",     "Lab 103",              "Lab",          "CSE"),
    ("1st",     "Lab 104",              "Lab",          "CSE"),
    ("1st",     "NSS Room",             "Staff Room",   "CSE"),
    ("1st",     "Staff Room",           "Staff Room",   "CSE"),
    ("1st",     "Washroom",             "Washroom",     "CSE"),
    # Second floor (IT)
    ("2nd",     "Classroom 201",        "Classroom",    "IT"),
    ("2nd",     "Classroom 202",        "Classroom",    "IT"),
    ("2nd",     "Classroom 203",        "Classroom",    "IT"),
    ("2nd",     "Classroom 204",        "Classroom",    "IT"),
    ("2nd",     "Classroom 211",        "Classroom",    "IT"),
    ("2nd",     "Lab 201",              "Lab",          "IT"),
    ("2nd",     "Lab 202",              "Lab",          "IT"),
    ("2nd",     "Lab 203",              "Lab",          "IT"),
    ("2nd",     "Lab 204",              "Lab",          "IT"),
    ("2nd",     "Library",              "Library",      "IT"),
    ("2nd",     "Staff Room",           "Staff Room",   "IT"),
    ("2nd",     "Washroom",             "Washroom",     "IT"),
    # Third floor (IoT)
    ("3rd",     "Classroom 301",        "Classroom",    "IoT"),
    ("3rd",     "Classroom 302",        "Classroom",    "IoT"),
    ("3rd",     "Classroom 303",        "Classroom",    "IoT"),
    ("3rd",     "Classroom 304",        "Classroom",    "IoT"),
    ("3rd",     "Classroom 311",        "Classroom",    "IoT"),
    ("3rd",     "Lab 301",              "Lab",          "IoT"),
    ("3rd",     "Lab 302",              "Lab",          "IoT"),
    ("3rd",     "Lab 303",              "Lab",          "IoT"),
    ("3rd",     "Lab 304",              "Lab",          "IoT"),
    ("3rd",     "Staff Room",           "Staff Room",   "IoT"),
    ("3rd",     "Washroom",             "Washroom",     "IoT"),
    # Fourth floor (AIDS + AIML)
    ("4th",     "CR1",                  "Classroom",    "AIDS"),
    ("4th",     "CR2",                  "Classroom",    "AIDS"),
    ("4th",     "CR3",                  "Classroom",    "AIDS"),
    ("4th",     "CR4",                  "Classroom",    "AIML"),
    ("4th",     "CR5",                  "Classroom",    "AIML"),
    ("4th",     "CR6",                  "Classroom",    "AIML"),
    ("4th",     "Lab 1",                "Lab",          "AIDS"),
    ("4th",     "Lab 2",                "Lab",          "AIDS"),
    ("4th",     "Lab 3",                "Lab",          "AIDS"),
    ("4th",     "Lab 4",                "Lab",          "AIDS"),
    ("4th",     "Lab 5",                "Lab",          "AIML"),
    ("4th",     "Lab 6",                "Lab",          "AIML"),
    ("4th",     "Lab 7",                "Lab",          "AIML"),
    ("4th",     "Lab 8",                "Lab",          "AIML"),
    ("4th",     "Staff Room",           "Staff Room",   "AIDS"),
    ("4th",     "Washroom",             "Washroom",     "AIDS"),
]

# ── Sample Complaints ──────────────────────────────────────────────────────────
# (text, category, location_string, dept_name, status)
SAMPLE_COMPLAINTS = [
    ("Water cooler on the fourth floor near CR3 is not working.", "Water & Sanitation", "Fourth Floor - CR3", "AIDS", "Open"),
    ("WiFi down on the entire fourth floor since Monday.", "IT & Network", "Fourth Floor - CR1", "AIDS", "In Progress"),
    ("Broken chair in CR5 on the fourth floor.", "Infrastructure & Furniture", "Fourth Floor - CR5", "AIML", "Open"),
    ("AC in Lab 7 on the fourth floor is not working.", "Electrical & Power", "Fourth Floor - Lab 7", "AIML", "Open"),
    ("Power cut in classroom 102 on the first floor.", "Electrical & Power", "First Floor - Classroom 102", "CSE", "Resolved"),
    ("Projector in classroom 201 on the second floor is not working.", "IT & Network", "Second Floor - Classroom 201", "IT", "Open"),
    ("Washroom on the third floor has no running water.", "Water & Sanitation", "Third Floor - Washroom", "IoT", "In Progress"),
    ("Garbage near the canteen has not been collected for 3 days.", "Cleanliness & Hygiene", "Canteen", "Canteen", "Open"),
    ("Canteen food quality is very poor. Found insects in food.", "Facilities & Equipment", "Canteen", "Canteen", "Open"),
    ("Staircase between second and third floor is very dark at night.", "Lighting", "Common - Staircase", "Maintenance", "Open"),
    ("Drain near the auditorium is blocked.", "Drainage & Plumbing", "Auditorium Floor - GST Auditorium", "Maintenance", "In Progress"),
    ("Fan in classroom 301 on the third floor is making loud noise.", "Electrical & Power", "Third Floor - Classroom 301", "IoT", "Open"),
    ("WiFi in the library on the second floor not working.", "IT & Network", "Second Floor - Library", "IT", "Resolved"),
    ("Water cooler near first floor NSS room is leaking.", "Water & Sanitation", "First Floor - NSS Room", "CSE", "Open"),
    ("Ceiling tiles cracked in classroom 203 second floor.", "Infrastructure & Furniture", "Second Floor - Classroom 203", "IT", "Open"),
    ("Power sockets in Lab 3 fourth floor not working.", "Electrical & Power", "Fourth Floor - Lab 3", "AIDS", "Open"),
    ("Library does not have enough seating during exam season.", "Facilities & Equipment", "Second Floor - Library", "IT", "Open"),
    ("Pipe burst near Mechanical Workshop 1.", "Drainage & Plumbing", "Auditorium Floor - Mechanical Workshop 1", "Maintenance", "In Progress"),
    ("Washroom on fourth floor is extremely dirty.", "Cleanliness & Hygiene", "Fourth Floor - Washroom", "AIDS", "Open"),
    ("Smart board in CR2 is stuck and cannot be turned off.", "IT & Network", "Fourth Floor - CR2", "AIDS", "Open"),
]

STATUSES   = ["Open", "In Progress", "Resolved"]


def _get_dept_id(dept_name: str, dept_map: dict) -> int | None:
    return dept_map.get(dept_name)


def seed_database():
    """Full reset and seed."""
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    try:
        print("\n🔄 Clearing existing data...")
        db.query(AuditLogORM).delete()
        db.query(ComplaintORM).delete()
        db.query(AcademicBranchDeptORM).delete()
        db.query(BranchORM).delete()
        db.query(LocationORM).delete()
        db.query(DepartmentAdminORM).delete()
        db.query(DepartmentORM).delete()
        db.query(UserORM).delete()
        db.commit()
        print("✓ Cleared all tables")

        # 1. Departments
        print("\n🏢 Creating Departments...")
        dept_map: dict[str, int] = {}
        for d in DEPARTMENTS:
            dept = DepartmentORM(name=d["name"], location=d["location"], created_at=datetime.utcnow())
            db.add(dept)
            db.commit()
            db.refresh(dept)
            dept_map[d["name"]] = dept.id
            print(f"  ✓ {d['name']} (ID: {dept.id})")

        # 2. Academic branches + junction links
        print("\n📚 Creating Academic Branches...")
        for b in BRANCHES:
            branch = BranchORM(name=b["name"], description=b["description"])
            db.add(branch)
        db.commit()
        for branch in db.query(BranchORM).all():
            dept_id = dept_map.get(branch.name)
            if dept_id:
                db.add(AcademicBranchDeptORM(branch_id=branch.id, dept_id=dept_id))
        db.commit()
        print(f"  ✓ {len(BRANCHES)} branches linked to departments")

        # 3. Locations
        print("\n📍 Creating Campus Locations...")
        for floor, room_name, facility_type, primary_branch in LOCATIONS_DATA:
            db.add(LocationORM(
                floor=floor, room_name=room_name,
                facility_type=facility_type, primary_branch=primary_branch,
            ))
        db.commit()
        print(f"  ✓ {len(LOCATIONS_DATA)} locations created")

        # 4. Super Admin
        print("\n👑 Creating Super Admin...")
        db.add(UserORM(
            user_id       = SUPER_ADMIN["user_id"],
            full_name     = SUPER_ADMIN["full_name"],
            email         = SUPER_ADMIN["email"],
            password_hash = hash_password(SUPER_ADMIN["password"]),
            role          = "super_admin",
            is_super_admin= True,
            is_active     = True,
            created_at    = datetime.utcnow(),
        ))
        db.commit()
        print(f"  ✓ {SUPER_ADMIN['email']} / {SUPER_ADMIN['password']}")

        # 5. Department Heads
        print("\n👔 Creating Department Heads...")
        for head in DEPARTMENT_HEADS:
            dept_id = dept_map[head["dept"]]
            db.add(UserORM(
                user_id       = head["user_id"],
                full_name     = head["full_name"],
                email         = head["email"],
                password_hash = hash_password(head["password"]),
                role          = "dept_head",
                is_super_admin= False,
                is_active     = True,
                dept_id       = dept_id,
                created_at    = datetime.utcnow(),
            ))
            db.commit()
            db.add(DepartmentAdminORM(
                user_id=head["user_id"], dept_id=dept_id, created_at=datetime.utcnow()
            ))
            db.commit()
            print(f"  ✓ {head['full_name']} → {head['dept']}  [{head['email']} / {head['password']}]")

        # 6. Sample Complaints
        print("\n📝 Creating Sample Complaints...")
        base_date = datetime.utcnow()
        for text, category, location, dept_name, status in SAMPLE_COMPLAINTS:
            dept_id = dept_map.get(dept_name)
            db.add(ComplaintORM(
                user_id         = SUPER_ADMIN["user_id"],
                text            = text,
                category        = category,
                priority        = random.choice(["Low", "Medium", "High"]),
                status          = status,
                location        = location,
                dept_id         = dept_id,
                submitted_at    = (base_date - timedelta(days=random.randint(0, 30))).date(),
                updated_at      = datetime.utcnow(),
                sentiment       = random.randint(30, 80),
                is_emergency    = False,
                demoted_by_admin= False,
                action_taken    = "Team dispatched. Resolution in progress." if status == "In Progress" else
                                  ("Issue resolved by department." if status == "Resolved" else ""),
            ))
        db.commit()
        print(f"  ✓ {len(SAMPLE_COMPLAINTS)} complaints created")

        # Summary
        print("\n" + "=" * 70)
        print("✅ DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print("\n🔐 LOGIN CREDENTIALS:")
        print(f"\n  SUPER ADMIN:")
        print(f"    {SUPER_ADMIN['email']} / {SUPER_ADMIN['password']}")
        print(f"\n  DEPARTMENT HEADS:")
        for head in DEPARTMENT_HEADS:
            print(f"    {head['dept']:15s} {head['email']} / {head['password']}")
        print("\n" + "=" * 70)

    except Exception as e:
        db.rollback()
        print(f"\n❌ ERROR: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
