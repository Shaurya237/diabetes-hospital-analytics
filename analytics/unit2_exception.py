 
import pandas as pd
from pathlib import Path


# Locate project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"


def analyze_hospital_data():

    try:
        print("Loading hospital dataset...\n")

        # Read dataset
        df = pd.read_csv(DATASET_PATH)

        print("Dataset loaded successfully!")

        # Check required columns
        required_columns = [
            "readmitted",
            "time_in_hospital",
            "num_medications"
        ]

        for column in required_columns:
            if column not in df.columns:
                raise KeyError(f"Missing column: {column}")

        # Calculate statistics
        total_encounters = len(df)

        readmitted = (df["readmitted"] == "<30").sum()

        average_stay = df["time_in_hospital"].mean()

        average_medications = df["num_medications"].mean()

        # Display results
        print("\n========== HOSPITAL ANALYSIS ==========")

        print("Total encounters:", total_encounters)

        print("Readmitted within 30 days:", readmitted)

        print("Average hospital stay:", round(average_stay, 2))

        print("Average medications:", round(average_medications, 2))

        print("=======================================")

    except FileNotFoundError:
        print("ERROR: Hospital dataset file not found.")

    except KeyError as error:
        print("ERROR: Required dataset column is missing.")
        print(error)

    except pd.errors.EmptyDataError:
        print("ERROR: Dataset file is empty.")

    except pd.errors.ParserError:
        print("ERROR: Dataset format is incorrect.")

    except ZeroDivisionError:
        print("ERROR: Division by zero occurred.")

    except Exception as error:
        print("UNEXPECTED ERROR:", error)

    else:
        print("\nHospital analysis completed successfully.")

    finally:
        print("Execution of hospital analysis finished.")


# Main program
if __name__ == "__main__":
    analyze_hospital_data()
