"""
Database module for pharmacy agent using DuckDB.
"""
import duckdb
import os
from datetime import datetime, timedelta
from pathlib import Path

DATABASE_PATH = os.getenv("DATABASE_PATH", "data/pharmacy.db")


def get_connection():
    """Get a DuckDB connection."""
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(DATABASE_PATH)


def seed_data():
    """
    Initialize the database with tables and seed data.
    Creates users, medications, and prescriptions tables.
    """
    conn = get_connection()
    
    # Create tables
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name VARCHAR NOT NULL,
            phone VARCHAR,
            email VARCHAR
        )
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            med_id INTEGER PRIMARY KEY,
            name VARCHAR NOT NULL,
            description TEXT,
            category VARCHAR NOT NULL,  -- Rx or OTC
            stock_quantity INTEGER NOT NULL,
            price DECIMAL(10, 2),
            side_effects TEXT,
            warnings TEXT
        )
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS prescriptions (
            prescription_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            med_id INTEGER NOT NULL,
            prescribed_date DATE NOT NULL,
            expiry_date DATE NOT NULL,
            refills_remaining INTEGER NOT NULL,
            status VARCHAR NOT NULL,  -- active, expired, fulfilled
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (med_id) REFERENCES medications(med_id)
        )
    """)
    
    # Check if data already exists
    user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if user_count > 0:
        conn.close()
        return  # Data already seeded
    
    # Seed 10 users
    users_data = [
        (1, "David Cohen", "+972-50-1234567", "david.cohen@example.com"),
        (2, "Sarah Levi", "+972-52-2345678", "sarah.levi@example.com"),
        (3, "Michael Mizrachi", "+972-54-3456789", "michael.m@example.com"),
        (4, "Rachel Avraham", "+972-50-4567890", "rachel.a@example.com"),
        (5, "Daniel Katz", "+972-52-5678901", "daniel.katz@example.com"),
        (6, "Yael Ben-David", "+972-54-6789012", "yael.bd@example.com"),
        (7, "Jonathan Shapiro", "+972-50-7890123", "jonathan.s@example.com"),
        (8, "Noa Goldman", "+972-52-8901234", "noa.goldman@example.com"),
        (9, "Eli Friedman", "+972-54-9012345", "eli.friedman@example.com"),
        (10, "Maya Rosenberg", "+972-50-0123456", "maya.r@example.com"),
    ]
    
    conn.executemany(
        "INSERT INTO users (user_id, name, phone, email) VALUES (?, ?, ?, ?)",
        users_data
    )
    
    # Seed 5 medications
    medications_data = [
        (
            1, 
            "Amoxicillin", 
            "Antibiotic used to treat various bacterial infections.",
            "Rx",
            150,
            45.00,
            "Nausea, diarrhea, skin rash, allergic reactions",
            "Do not use if allergic to penicillin. Complete full course even if feeling better."
        ),
        (
            2,
            "Ibuprofen",
            "Nonsteroidal anti-inflammatory drug (NSAID) for pain and inflammation.",
            "OTC",
            300,
            12.00,
            "Stomach upset, nausea, heartburn, dizziness",
            "Take with food. Do not exceed recommended dose. Avoid with other NSAIDs."
        ),
        (
            3,
            "Lisinopril",
            "ACE inhibitor for treating high blood pressure and heart failure.",
            "Rx",
            200,
            38.00,
            "Dizziness, headache, persistent dry cough, fatigue",
            "Avoid potassium supplements. Monitor blood pressure regularly. Can cause birth defects - avoid during pregnancy."
        ),
        (
            4,
            "Metformin",
            "Oral diabetes medication that helps control blood sugar levels.",
            "Rx",
            180,
            25.00,
            "Stomach upset, diarrhea, nausea, metallic taste",
            "Take with meals. Monitor blood sugar levels. Inform doctor if planning surgery or contrast imaging."
        ),
        (
            5,
            "Atorvastatin",
            "Statin medication used to lower cholesterol and prevent cardiovascular disease.",
            "Rx",
            220,
            52.00,
            "Muscle pain, weakness, digestive problems, increased blood sugar",
            "Avoid grapefruit juice. Report unexplained muscle pain. Regular liver function tests recommended."
        ),
    ]
    
    conn.executemany(
        """INSERT INTO medications 
           (med_id, name, description, category, stock_quantity, price, side_effects, warnings) 
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        medications_data
    )
    
    # Seed prescriptions - 3+ active prescriptions for different users
    today = datetime.now().date()
    prescriptions_data = [
        (1, 1, 1, today - timedelta(days=10), today + timedelta(days=80), 2, "active"),  # David - Amoxicillin
        (2, 3, 3, today - timedelta(days=30), today + timedelta(days=335), 5, "active"),  # Michael - Lisinopril
        (3, 5, 4, today - timedelta(days=45), today + timedelta(days=320), 4, "active"),  # Daniel - Metformin
        (4, 7, 5, today - timedelta(days=20), today + timedelta(days=345), 3, "active"),  # Jonathan - Atorvastatin
        (5, 2, 1, today - timedelta(days=95), today - timedelta(days=5), 0, "expired"),  # Sarah - Amoxicillin (expired)
    ]
    
    conn.executemany(
        """INSERT INTO prescriptions 
           (prescription_id, user_id, med_id, prescribed_date, expiry_date, refills_remaining, status) 
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        prescriptions_data
    )
    
    conn.close()
    print("Database seeded successfully with users, medications, and prescriptions.")


def get_medication_info(med_name: str) -> dict:
    """Get medication information by name."""
    conn = get_connection()
    result = conn.execute(
        """SELECT med_id, name, description, category, stock_quantity, price, side_effects, warnings 
           FROM medications 
           WHERE LOWER(name) = LOWER(?)""",
        [med_name]
    ).fetchone()
    conn.close()
    
    if result:
        return {
            "med_id": result[0],
            "name": result[1],
            "description": result[2],
            "category": result[3],
            "stock_quantity": result[4],
            "price": result[5],
            "side_effects": result[6],
            "warnings": result[7]
        }
    return None


def check_stock(med_name: str) -> dict:
    """Check inventory for a medication."""
    conn = get_connection()
    result = conn.execute(
        """SELECT name, stock_quantity, category, price 
           FROM medications 
           WHERE LOWER(name) = LOWER(?)""",
        [med_name]
    ).fetchone()
    conn.close()
    
    if result:
        return {
            "name": result[0],
            "stock_quantity": result[1],
            "category": result[2],
            "price": result[3],
            "in_stock": result[1] > 0
        }
    return None


def verify_user_prescription(user_name: str, med_name: str) -> dict:
    """Verify if a user has an active prescription for a medication."""
    conn = get_connection()
    result = conn.execute(
        """SELECT 
               p.prescription_id, 
               u.name as user_name,
               m.name as medication_name,
               p.prescribed_date,
               p.expiry_date,
               p.refills_remaining,
               p.status
           FROM prescriptions p
           JOIN users u ON p.user_id = u.user_id
           JOIN medications m ON p.med_id = m.med_id
           WHERE LOWER(u.name) = LOWER(?)
           AND LOWER(m.name) = LOWER(?)
           AND p.status = 'active'
           AND p.expiry_date >= CURRENT_DATE""",
        [user_name, med_name]
    ).fetchone()
    conn.close()
    
    if result:
        return {
            "prescription_id": result[0],
            "user_name": result[1],
            "medication_name": result[2],
            "prescribed_date": str(result[3]),
            "expiry_date": str(result[4]),
            "refills_remaining": result[5],
            "status": result[6],
            "is_valid": True
        }
    return {"is_valid": False}
