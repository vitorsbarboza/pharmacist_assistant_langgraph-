import duckdb
import os
from datetime import datetime, timedelta
from pathlib import Path


class Database:
    def __init__(self, db_path: str = "data/pharmacy.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = duckdb.connect(db_path)
        self._create_tables()

    def _create_tables(self):
        """Create necessary tables if they don't exist."""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name VARCHAR,
                email VARCHAR,
                phone VARCHAR,
                created_at TIMESTAMP
            )
        """)

        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS medications (
                id INTEGER PRIMARY KEY,
                name VARCHAR,
                generic_name VARCHAR,
                type VARCHAR,  -- 'Rx' or 'OTC'
                description TEXT,
                dosage_form VARCHAR,
                common_uses TEXT,
                side_effects TEXT,
                contraindications TEXT,
                stock_quantity INTEGER,
                price DECIMAL(10, 2)
            )
        """)

        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS prescriptions (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                medication_id INTEGER,
                prescribed_date TIMESTAMP,
                expiry_date TIMESTAMP,
                dosage VARCHAR,
                instructions TEXT,
                status VARCHAR,  -- 'active', 'expired', 'fulfilled'
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (medication_id) REFERENCES medications(id)
            )
        """)

    def seed_data(self):
        """Seed the database with initial data."""
        # Check if data already exists
        existing_users = self.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing_users > 0:
            print("Database already seeded. Skipping...")
            return

        # Seed users
        users = [
            (1, "Sarah Cohen", "sarah.cohen@email.com", "+972-50-1234567"),
            (2, "David Levi", "david.levi@email.com", "+972-52-2345678"),
            (3, "Rachel Mizrahi", "rachel.m@email.com", "+972-54-3456789"),
            (4, "Yosef Katz", "yosef.katz@email.com", "+972-50-4567890"),
            (5, "Miriam Goldstein", "miriam.g@email.com", "+972-52-5678901"),
            (6, "Avi Rosenberg", "avi.r@email.com", "+972-54-6789012"),
            (7, "Tamar Ben-David", "tamar.bd@email.com", "+972-50-7890123"),
            (8, "Eli Schwartz", "eli.schwartz@email.com", "+972-52-8901234"),
            (9, "Noa Friedman", "noa.f@email.com", "+972-54-9012345"),
            (10, "Michael Kaplan", "michael.k@email.com", "+972-50-0123456")
        ]

        for user_id, name, email, phone in users:
            self.conn.execute(
                "INSERT INTO users (id, name, email, phone, created_at) VALUES (?, ?, ?, ?, ?)",
                [user_id, name, email, phone, datetime.now()]
            )

        # Seed medications
        medications = [
            (
                1, "Amoxicillin", "Amoxicillin", "Rx",
                "Amoxicillin is a penicillin antibiotic that fights bacteria in the body.",
                "Capsule",
                "Treatment of bacterial infections including ear infections, pneumonia, urinary tract infections, and skin infections.",
                "Nausea, vomiting, diarrhea, rash, and yeast infections.",
                "Allergic reactions to penicillin or cephalosporin antibiotics.",
                150, 45.50
            ),
            (
                2, "Ibuprofen", "Ibuprofen", "OTC",
                "Ibuprofen is a nonsteroidal anti-inflammatory drug (NSAID) used to reduce fever and treat pain or inflammation.",
                "Tablet",
                "Relief of pain from headaches, dental pain, menstrual cramps, muscle aches, and arthritis. Also used to reduce fever.",
                "Upset stomach, mild heartburn, nausea, vomiting, bloating, gas, diarrhea, constipation, dizziness, nervousness.",
                "History of allergic reaction to aspirin or any other NSAID. Active stomach/intestinal bleeding.",
                500, 18.90
            ),
            (
                3, "Lisinopril", "Lisinopril", "Rx",
                "Lisinopril is an ACE inhibitor used to treat high blood pressure and heart failure.",
                "Tablet",
                "Treatment of high blood pressure (hypertension), heart failure, and to improve survival after a heart attack.",
                "Dizziness, headache, persistent dry cough, fatigue, nausea.",
                "Pregnancy, history of angioedema, bilateral renal artery stenosis.",
                200, 32.75
            ),
            (
                4, "Metformin", "Metformin HCl", "Rx",
                "Metformin is an oral diabetes medicine that helps control blood sugar levels.",
                "Tablet",
                "Treatment of type 2 diabetes, often combined with diet and exercise. Also used in polycystic ovary syndrome (PCOS).",
                "Nausea, vomiting, stomach upset, diarrhea, weakness, metallic taste in mouth.",
                "Severe kidney disease, metabolic acidosis, diabetic ketoacidosis.",
                300, 28.60
            ),
            (
                5, "Atorvastatin", "Atorvastatin Calcium", "Rx",
                "Atorvastatin is a statin medication used to prevent cardiovascular disease and treat abnormal lipid levels.",
                "Tablet",
                "Lowering cholesterol and triglyceride levels in the blood, reducing the risk of heart attack and stroke.",
                "Muscle pain, diarrhea, upset stomach, mild memory problems or confusion.",
                "Active liver disease, pregnancy, breastfeeding.",
                250, 55.20
            )
        ]

        for med_data in medications:
            self.conn.execute(
                """INSERT INTO medications 
                (id, name, generic_name, type, description, dosage_form, common_uses, 
                side_effects, contraindications, stock_quantity, price) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                med_data
            )

        # Seed prescriptions
        now = datetime.now()
        prescriptions = [
            (1, 1, 1, now - timedelta(days=5), now + timedelta(days=25), "500mg twice daily", "Take with food. Complete full course.", "active"),
            (2, 3, 3, now - timedelta(days=30), now + timedelta(days=335), "10mg once daily", "Take in the morning. Monitor blood pressure.", "active"),
            (3, 5, 4, now - timedelta(days=60), now + timedelta(days=305), "500mg twice daily", "Take with meals. Monitor blood sugar levels.", "active"),
            (4, 7, 5, now - timedelta(days=90), now + timedelta(days=275), "20mg once daily", "Take in the evening. Avoid grapefruit juice.", "active"),
            (5, 2, 1, now - timedelta(days=45), now - timedelta(days=5), "250mg three times daily", "Completed course.", "fulfilled"),
        ]

        for presc_data in prescriptions:
            self.conn.execute(
                """INSERT INTO prescriptions 
                (id, user_id, medication_id, prescribed_date, expiry_date, dosage, instructions, status) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                presc_data
            )

        self.conn.commit()
        print("Database seeded successfully!")

    def get_medication_info(self, medication_name: str):
        """Get detailed information about a medication."""
        result = self.conn.execute(
            """SELECT id, name, generic_name, type, description, dosage_form, 
            common_uses, side_effects, contraindications, stock_quantity, price 
            FROM medications WHERE LOWER(name) = LOWER(?) OR LOWER(generic_name) = LOWER(?)""",
            [medication_name, medication_name]
        ).fetchone()
        
        if result:
            return {
                "id": result[0],
                "name": result[1],
                "generic_name": result[2],
                "type": result[3],
                "description": result[4],
                "dosage_form": result[5],
                "common_uses": result[6],
                "side_effects": result[7],
                "contraindications": result[8],
                "stock_quantity": result[9],
                "price": float(result[10])
            }
        return None

    def check_inventory(self, medication_name: str):
        """Check inventory for a specific medication."""
        result = self.conn.execute(
            """SELECT name, stock_quantity, price, type 
            FROM medications WHERE LOWER(name) = LOWER(?) OR LOWER(generic_name) = LOWER(?)""",
            [medication_name, medication_name]
        ).fetchone()
        
        if result:
            return {
                "name": result[0],
                "stock_quantity": result[1],
                "price": float(result[2]),
                "type": result[3],
                "in_stock": result[1] > 0
            }
        return None

    def verify_prescription(self, user_name: str, medication_name: str):
        """Verify if a user has an active prescription for a medication."""
        result = self.conn.execute(
            """SELECT p.id, p.dosage, p.instructions, p.prescribed_date, p.expiry_date, 
            u.name, m.name, p.status
            FROM prescriptions p
            JOIN users u ON p.user_id = u.id
            JOIN medications m ON p.medication_id = m.id
            WHERE LOWER(u.name) = LOWER(?) 
            AND (LOWER(m.name) = LOWER(?) OR LOWER(m.generic_name) = LOWER(?))
            AND p.status = 'active'
            AND p.expiry_date > ?""",
            [user_name, medication_name, medication_name, datetime.now()]
        ).fetchone()
        
        if result:
            return {
                "prescription_id": result[0],
                "dosage": result[1],
                "instructions": result[2],
                "prescribed_date": result[3].isoformat(),
                "expiry_date": result[4].isoformat(),
                "user_name": result[5],
                "medication_name": result[6],
                "status": result[7],
                "is_valid": True
            }
        return {"is_valid": False, "message": "No active prescription found"}

    def close(self):
        """Close the database connection."""
        self.conn.close()
