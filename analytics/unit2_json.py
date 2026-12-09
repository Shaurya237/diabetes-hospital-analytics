
import json
import pandas as pd
from pathlib import Path


# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset location
DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"

# JSON output location
OUTPUT_DIR = BASE_DIR / "analytics" / "data"
OUTPUT_PATH = OUTPUT_DIR / "diabetes_summary.json"


def generate_json_report():

    try:
        # Read the hospital dataset
        df = pd.read_csv(DATASET_PATH)

        # Check whether required column exists
        if "readmitted" not in df.columns:
            raise KeyError("The readmitted column is missing.")

        # Calculate readmission statistics
        readmission_counts = df["readmitted"].value_counts()

        # Create a Python dictionary
        report = {
            "project": "Diabetes Hospital Analytics System",
            "total_encounters": int(len(df)),
            "readmitted_within_30_days": int(
                readmission_counts.get("<30", 0)
            ),
            "readmitted_after_30_days": int(
                readmission_counts.get(">30", 0)
            ),
            "not_readmitted": int(
                readmission_counts.get("NO", 0)
            )
        }

        # Create output directory if it does not exist
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        # Write dictionary into a JSON file
        with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print("JSON report generated successfully!")

        # Read the JSON file
        with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
            saved_report = json.load(file)

        print("\n========== JSON REPORT ==========")

        for key, value in saved_report.items():
            print(f"{key}: {value}")

        print("=================================")

    except FileNotFoundError:
        print("Error: Dataset file was not found.")

    except KeyError as error:
        print(f"Error: Required column missing: {error}")

    except pd.errors.EmptyDataError:
        print("Error: Dataset file is empty.")

    except Exception as error:
        print(f"Unexpected error: {error}")


if __name__ == "__main__":
    generate_json_report()
