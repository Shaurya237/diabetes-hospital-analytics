
import sqlite3
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"

DATABASE_PATH = BASE_DIR / "analytics" / "data" / "diabetes_hospital.db"


def create_database():

    connection = None

    try:
        print("Loading hospital dataset...\n")

        required_columns = [
            "encounter_id",
            "patient_nbr",
            "age",
            "time_in_hospital",
            "num_medications",
            "insulin",
            "readmitted"
        ]

        df = pd.read_csv(DATASET_PATH, usecols=required_columns)

        print("Dataset loaded successfully!")

        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

        connection = sqlite3.connect(DATABASE_PATH)
        cursor = connection.cursor()

        # CREATE TABLE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS encounters (
                encounter_id INTEGER PRIMARY KEY,
                patient_nbr INTEGER,
                age TEXT,
                time_in_hospital INTEGER,
                num_medications INTEGER,
                insulin TEXT,
                readmitted TEXT
            )
        """)

        print("Database table created successfully!")

        # INSERT RECORDS
        records = [
            (
                int(row[0]),
                int(row[1]),
                str(row[2]),
                int(row[3]),
                int(row[4]),
                str(row[5]),
                str(row[6])
            )
            for row in df.itertuples(index=False, name=None)
        ]

        cursor.executemany("""
            INSERT OR REPLACE INTO encounters
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, records)

        connection.commit()

        print("Records inserted successfully!")

        # COUNT RECORDS
        cursor.execute("SELECT COUNT(*) FROM encounters")
        print("\nTotal records:", cursor.fetchone()[0])

        # SELECT RECORDS
        cursor.execute("""
            SELECT encounter_id, patient_nbr, age, readmitted
            FROM encounters
            WHERE readmitted = '<30'
            LIMIT 5
        """)

        print("\nPatients readmitted within 30 days:")

        for record in cursor.fetchall():
            print(record)

        # UPDATE OPERATION - TEST RECORD
        print("\n========== UPDATE OPERATION ==========")

        test_record = (
            999999999,
            123456789,
            "Test Age",
            5,
            10,
            "No",
            "NO"
        )

        cursor.execute("""
            INSERT OR REPLACE INTO encounters
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, test_record)

        connection.commit()

        cursor.execute("""
            UPDATE encounters
            SET insulin = 'Steady'
            WHERE encounter_id = 999999999
        """)

        connection.commit()

        cursor.execute("""
            SELECT encounter_id, insulin
            FROM encounters
            WHERE encounter_id = 999999999
        """)

        print("Updated record:", cursor.fetchone())

        # DELETE OPERATION - REMOVE TEST RECORD
        print("\n========== DELETE OPERATION ==========")

        cursor.execute("""
            DELETE FROM encounters
            WHERE encounter_id = 999999999
        """)

        connection.commit()

        cursor.execute("""
            SELECT COUNT(*)
            FROM encounters
            WHERE encounter_id = 999999999
        """)

        print("Test records remaining:", cursor.fetchone()[0])

        # VERIFY ORIGINAL RECORD COUNT
        cursor.execute("SELECT COUNT(*) FROM encounters")

        print("\nFinal hospital records:", cursor.fetchone()[0])

        print("\nSQLite operations completed successfully!")

    except FileNotFoundError:
        print("ERROR: Dataset file not found.")

    except KeyError as error:
        print("ERROR: Required column missing:", error)

    except sqlite3.Error as error:
        print("DATABASE ERROR:", error)

    except Exception as error:
        print("UNEXPECTED ERROR:", error)

    finally:
        if connection is not None:
            connection.close()

        print("Database connection closed.")


if __name__ == "__main__":
    create_database()
