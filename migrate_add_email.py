import sqlite3
import os

DB_PATH = "ssms.db"

print("=" * 70)
print("🔄 Database Migration - Add Email Column (Safe Mode)")
print("=" * 70)

if not os.path.exists(DB_PATH):
    print("\n❌ Database not found! Please run app first.")
    exit(1)

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Detect table name
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [t[0].lower() for t in cursor.fetchall()]

    table_name = "student" if "student" in tables else "students" if "students" in tables else None

    if not table_name:
        print("\n❌ No student table found!")
        exit(1)
    
    print(f"\n📌 Using Table → {table_name}")

    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [c[1] for c in cursor.fetchall()]

    if "email" in columns:
        print("\n✅ Email column already exists! No changes required.")
        exit(0)

    print("\n🆕 Adding 'email' column (NULL allowed)...")
    cursor.execute(f"""
        ALTER TABLE {table_name}
        ADD COLUMN email VARCHAR(120) DEFAULT NULL
    """)

    conn.commit()
    print("🎯 Column added successfully!")
    print("\n⚠ Email is not UNIQUE yet (expected)")

    print("\n✨ Migration Complete!")
    print("➡ Restart your Flask app now.")

except sqlite3.Error as e:
    print(f"\n❌ SQLite Error: {e}")

finally:
    conn.close()
    print("\n" + "=" * 70)
