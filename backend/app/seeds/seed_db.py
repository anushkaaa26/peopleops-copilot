"""Seed synthetic HR analytics DuckDB database (1,200 employee rows) for Kaveri Digital Group."""
from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path
import duckdb

from app.config import get_settings

FIRST_NAMES_MALE = [
    "Aarav", "Vivaan", "Aditya", "Rohan", "Kabir", "Arjun", "Siddharth", "Vikram",
    "Karthik", "Pranav", "Nikhil", "Ishaan", "Dev", "Rahul", "Manish", "Harsh",
    "Anirudh", "Varun", "Kunal", "Tushar", "Deepak", "Saurabh", "Yash", "Gaurav",
]

FIRST_NAMES_FEMALE = [
    "Ananya", "Priya", "Sneha", "Kavya", "Meera", "Diya", "Neha", "Pooja",
    "Riya", "Shruti", "Nandini", "Ishita", "Aishwarya", "Tanvi", "Aditi", "Sanya",
    "Swati", "Kritika", "Bhavna", "Pallavi", "Fatima", "Simran", "Radhika", "Nidhi",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Patel", "Nair", "Deshmukh", "Chatterjee", "Kulkarni",
    "Iyer", "Reddy", "Singh", "Malhotra", "Joshi", "Agarwal", "Mehta", "Kapoor",
    "Bhatia", "Bansal", "Chopra", "Saxena", "Tiwari", "Rao", "Das", "Menon",
    "Bose", "Mishra", "Khanna", "Chauhan", "Srivastava", "Yadav",
]

ENTITIES = ["BazaarX", "LogiFlow", "BrandCraft"]
ENTITY_WEIGHTS = [0.45, 0.32, 0.23]

LOCATIONS = ["Gurugram HQ", "Bengaluru", "Mumbai", "Hyderabad", "Delhi NCR"]
LOCATION_WEIGHTS = [0.56, 0.20, 0.11, 0.08, 0.05]

DEPARTMENT_ROLES: dict[str, list[tuple[str, tuple[int, int]]]] = {
    "Engineering": [
        ("Software Engineer", (1400000, 2400000)),
        ("Senior Software Engineer", (2400000, 4000000)),
        ("Staff Software Engineer", (4200000, 6200000)),
        ("QA Automation Engineer", (1100000, 2000000)),
        ("Platform SRE", (2000000, 3600000)),
    ],
    "Data & AI": [
        ("Data Analyst", (1200000, 2000000)),
        ("AI Engineer", (2200000, 3800000)),
        ("Senior ML Engineer", (3200000, 5200000)),
        ("Analytics Engineer", (1800000, 3000000)),
    ],
    "Product": [
        ("Associate Product Manager", (1600000, 2400000)),
        ("Product Manager", (2600000, 4000000)),
        ("Senior Product Manager", (3800000, 5800000)),
        ("Product Designer", (1600000, 3000000)),
    ],
    "Operations": [
        ("Supply Chain Coordinator", (750000, 1400000)),
        ("Fulfillment Ops Manager", (1500000, 2600000)),
        ("Logistics Fleet Lead", (1800000, 3100000)),
        ("Vendor Onboarding Specialist", (900000, 1600000)),
    ],
    "Growth & Marketing": [
        ("Growth Analyst", (1200000, 2100000)),
        ("Performance Marketing Manager", (1800000, 3200000)),
        ("Brand Partnerships Lead", (2200000, 3600000)),
        ("CRM Retention Specialist", (1100000, 1900000)),
    ],
    "Customer Success": [
        ("Merchant Support Specialist", (650000, 1100000)),
        ("Key Account Manager", (1400000, 2400000)),
        ("Enterprise Success Lead", (2100000, 3400000)),
    ],
    "People & HR": [
        ("Talent Acquisition Specialist", (1100000, 2000000)),
        ("HR Business Partner", (1800000, 3200000)),
        ("People Operations Analyst", (1200000, 2100000)),
    ],
    "Finance & Legal": [
        ("Financial Analyst", (1300000, 2200000)),
        ("Payroll & Compliance Specialist", (1100000, 1900000)),
        ("Corporate Legal Counsel", (2400000, 4200000)),
    ],
}

DEPT_WEIGHTS = [0.28, 0.11, 0.10, 0.19, 0.12, 0.10, 0.05, 0.05]

# Realistic baseline attrition probability per department
DEPT_ATTRITION_BASE = {
    "Engineering": 0.27,
    "Data & AI": 0.23,
    "Product": 0.24,
    "Operations": 0.42,
    "Growth & Marketing": 0.36,
    "Customer Success": 0.44,
    "People & HR": 0.22,
    "Finance & Legal": 0.20,
}


def _make_pan(rng: random.Random) -> str:
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return (
        "".join(rng.choices(letters, k=3))
        + "P"
        + rng.choice(letters)
        + f"{rng.randint(1000, 9999)}"
        + rng.choice(letters)
    )


def _make_phone(rng: random.Random) -> str:
    first_digit = rng.choice(["9", "8", "7", "6"])
    rest = "".join(str(rng.randint(0, 9)) for _ in range(9))
    return f"+91-{first_digit}{rest}"


def seed_duckdb(force: bool = False, db_path: Path | None = None) -> Path:
    """Create and populate hr_analytics.duckdb with 1,200 employee rows (800 active, 400 exited)."""
    settings = get_settings()
    target_path = db_path or settings.duckdb_path
    target_path.parent.mkdir(parents=True, exist_ok=True)

    if target_path.exists() and not force:
        # Verify row count is already 1200
        try:
            con = duckdb.connect(str(target_path), read_only=True)
            count = con.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
            con.close()
            if count == 1200:
                return target_path
        except Exception:
            pass

    if target_path.exists():
        target_path.unlink()

    rng = random.Random(42)
    depts = list(DEPARTMENT_ROLES.keys())
    today = date(2026, 12, 15)

    rows = []
    # Exact 800 active (attrition_flag=False) + 400 historical exited (attrition_flag=True) = 1,200
    # We generate 1,200 employees and assign exact 400 attrition flags weighted by department/tenure/rating.
    candidates = []
    for idx in range(1, 1201):
        emp_id = f"KDG-{idx:04d}"
        is_female = rng.random() < 0.39
        first = rng.choice(FIRST_NAMES_FEMALE if is_female else FIRST_NAMES_MALE)
        last = rng.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        gender = "Female" if is_female else "Male"

        entity = rng.choices(ENTITIES, weights=ENTITY_WEIGHTS, k=1)[0]
        department = rng.choices(depts, weights=DEPT_WEIGHTS, k=1)[0]
        role_title, (ctc_min, ctc_max) = rng.choice(DEPARTMENT_ROLES[department])
        location = rng.choices(LOCATIONS, weights=LOCATION_WEIGHTS, k=1)[0]

        tenure_months = rng.randint(2, 72)
        join_date = today - timedelta(days=tenure_months * 30 + rng.randint(0, 28))

        rating_roll = rng.random()
        if rating_roll < 0.10:
            performance_rating = 5
        elif rating_roll < 0.36:
            performance_rating = 4
        elif rating_roll < 0.88:
            performance_rating = 3
        elif rating_roll < 0.96:
            performance_rating = 2
        else:
            performance_rating = 1

        # Time to hire realistic by department
        base_tth = 42 if department in ("Engineering", "Data & AI", "Product") else 26
        time_to_hire_days = max(12, min(85, int(rng.gauss(base_tth, 11))))

        # Annual CTC scaled slightly with tenure & rating
        ctc_factor = rng.uniform(0.15, 0.92)
        annual_ctc = int(round((ctc_min + (ctc_max - ctc_min) * ctc_factor) / 10000) * 10000)

        pan_number = _make_pan(rng)
        email_domain = rng.choice(["gmail.com", "outlook.com", "yahoo.co.in"])
        personal_email = f"{first.lower()}.{last.lower()}{idx % 97}@{email_domain}"
        phone = _make_phone(rng)

        # Attrition propensity score for ranking exactly 400 historical attrition records
        propensity = DEPT_ATTRITION_BASE[department]
        if performance_rating <= 2:
            propensity += 0.35
        if tenure_months < 12:
            propensity += 0.10
        if location != "Gurugram HQ":
            propensity += 0.05
        noise = rng.uniform(-0.18, 0.18)

        candidates.append({
            "emp_id": emp_id,
            "full_name": full_name,
            "gender": gender,
            "entity": entity,
            "department": department,
            "role": role_title,
            "location": location,
            "join_date": join_date,
            "tenure_months": tenure_months,
            "performance_rating": performance_rating,
            "attrition_score": propensity + noise,
            "time_to_hire_days": time_to_hire_days,
            "annual_ctc": annual_ctc,
            "pan_number": pan_number,
            "personal_email": personal_email,
            "phone": phone,
        })

    # Top 400 by attrition_score get attrition_flag = True -> exact 800 active, 400 exited!
    sorted_indices = sorted(range(len(candidates)), key=lambda i: candidates[i]["attrition_score"], reverse=True)
    attrited_idx_set = set(sorted_indices[:400])

    for i, c in enumerate(candidates):
        rows.append((
            c["emp_id"],
            c["full_name"],
            c["gender"],
            c["entity"],
            c["department"],
            c["role"],
            c["location"],
            c["join_date"],
            c["tenure_months"],
            c["performance_rating"],
            i in attrited_idx_set,
            c["time_to_hire_days"],
            c["annual_ctc"],
            c["pan_number"],
            c["personal_email"],
            c["phone"],
        ))

    con = duckdb.connect(str(target_path))
    con.execute("""
        CREATE TABLE employees (
            emp_id VARCHAR PRIMARY KEY,
            full_name VARCHAR NOT NULL,
            gender VARCHAR NOT NULL,
            entity VARCHAR NOT NULL,
            department VARCHAR NOT NULL,
            role VARCHAR NOT NULL,
            location VARCHAR NOT NULL,
            join_date DATE NOT NULL,
            tenure_months INTEGER NOT NULL,
            performance_rating INTEGER NOT NULL,
            attrition_flag BOOLEAN NOT NULL,
            time_to_hire_days INTEGER NOT NULL,
            annual_ctc INTEGER NOT NULL,
            pan_number VARCHAR NOT NULL,
            personal_email VARCHAR NOT NULL,
            phone VARCHAR NOT NULL
        )
    """)
    con.executemany(
        """
        INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    con.close()
    return target_path
