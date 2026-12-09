
import json
import sqlite3

from pathlib import Path

from django.shortcuts import render


BASE_DIR = Path(__file__).resolve().parent.parent

JSON_PATH = BASE_DIR / "analytics" / "data" / "diabetes_summary.json"
DATABASE_PATH = BASE_DIR / "analytics" / "data" / "diabetes_hospital.db"


def python_development(request):

    # ----------------------------------
    # 1. JSON HANDLING
    # ----------------------------------

    json_report = {}
    json_status = "Not loaded"
    json_error = ""

    try:
        with open(JSON_PATH, "r", encoding="utf-8") as file:
            json_report = json.load(file)

        json_status = "Successfully loaded"

    except FileNotFoundError:
        json_status = "File not found"
        json_error = "The JSON report file does not exist."

    except json.JSONDecodeError:
        json_status = "Invalid JSON"
        json_error = "The JSON file contains invalid data."

    except Exception as error:
        json_status = "Error"
        json_error = str(error)

    # ----------------------------------
    # 2. SQLITE DATABASE OPERATIONS
    # ----------------------------------

    database_status = "Not connected"
    database_error = ""
    database_count = 0
    sample_records = []

    try:
        connection = sqlite3.connect(DATABASE_PATH)

        cursor = connection.cursor()

        # Count all hospital encounters
        cursor.execute(
            "SELECT COUNT(*) FROM encounters"
        )

        database_count = cursor.fetchone()[0]

        # Retrieve sample patient records
        cursor.execute("""
            SELECT
                encounter_id,
                patient_nbr,
                age,
                time_in_hospital,
                num_medications,
                readmitted
            FROM encounters
            ORDER BY encounter_id
            LIMIT 10
        """)

        sample_records = cursor.fetchall()

        database_status = "Successfully connected"

        cursor.close()
        connection.close()

    except sqlite3.Error as error:
        database_status = "Database error"
        database_error = str(error)

    except Exception as error:
        database_status = "Unexpected error"
        database_error = str(error)

    # ----------------------------------
    # 3. EXCEPTION HANDLING DEMONSTRATION
    # ----------------------------------

    exception_examples = [
        {
            "name": "FileNotFoundError",
            "description": "Occurs when the requested file does not exist."
        },
        {
            "name": "JSONDecodeError",
            "description": "Occurs when JSON data has an invalid format."
        },
        {
            "name": "sqlite3.Error",
            "description": "Handles errors related to SQLite database operations."
        },
        {
            "name": "Exception",
            "description": "Handles unexpected errors in the application."
        }
    ]

    # ----------------------------------
    # 4. SEND DATA TO HTML TEMPLATE
    # ----------------------------------

    context = {
        "json_report": json_report,
        "json_status": json_status,
        "json_error": json_error,

        "database_status": database_status,
        "database_error": database_error,
        "database_count": database_count,
        "sample_records": sample_records,

        "exception_examples": exception_examples,
    }

    return render(
        request,
        "analytics/python_development.html",
        context
    )
