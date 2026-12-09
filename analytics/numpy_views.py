
import numpy as np
import pandas as pd

from pathlib import Path
from django.shortcuts import render


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"


def numpy_analysis(request):

    # 1. ARRAY CREATION
    hospital_stays = np.array(
        pd.read_csv(DATASET_PATH)["time_in_hospital"]
    )

    df = pd.read_csv(DATASET_PATH)

    medication_counts = np.array(df["num_medications"])

    # 2. ARRAY ATTRIBUTES
    array_dimensions = hospital_stays.ndim
    array_shape = hospital_stays.shape
    array_size = hospital_stays.size
    array_dtype = str(hospital_stays.dtype)

    # 3. INDEXING AND SLICING
    first_element = int(hospital_stays[0])
    first_five_elements = hospital_stays[:5].tolist()
    last_five_elements = hospital_stays[-5:].tolist()
    first_five_medications = medication_counts[:5].tolist()

    # 4. ARRAY OPERATIONS
    first_five_stays = hospital_stays[:5]

    increased_stays = (first_five_stays + 1).tolist()
    decreased_stays = (first_five_stays - 1).tolist()
    doubled_stays = (first_five_stays * 2).tolist()

    total_stays = int(np.sum(hospital_stays))

    stays_above_10_count = int(
        np.count_nonzero(hospital_stays > 10)
    )

    # 5. STATISTICAL OPERATIONS
    average_stay = round(float(np.mean(hospital_stays)), 2)
    median_stay = round(float(np.median(hospital_stays)), 2)
    standard_deviation = round(float(np.std(hospital_stays)), 2)

    minimum_stay = int(np.min(hospital_stays))
    maximum_stay = int(np.max(hospital_stays))

    average_medications = round(
        float(np.mean(medication_counts)), 2
    )

    # 6. PRACTICAL APPLICATION
    short_stays = int(np.count_nonzero(hospital_stays <= 3))

    medium_stays = int(
        np.count_nonzero(
            (hospital_stays >= 4) & (hospital_stays <= 7)
        )
    )

    long_stays = int(np.count_nonzero(hospital_stays > 7))

    readmission_array = df["readmitted"].to_numpy()

    early_readmissions = int(
        np.count_nonzero(readmission_array == "<30")
    )

    not_readmitted = int(
        np.count_nonzero(readmission_array == "NO")
    )

    context = {
        "total_encounters": len(df),

        "array_dimensions": array_dimensions,
        "array_shape": array_shape,
        "array_size": array_size,
        "array_dtype": array_dtype,

        "first_element": first_element,
        "first_five_elements": first_five_elements,
        "last_five_elements": last_five_elements,
        "first_five_medications": first_five_medications,

        "increased_stays": increased_stays,
        "decreased_stays": decreased_stays,
        "doubled_stays": doubled_stays,
        "total_stays": total_stays,
        "stays_above_10_count": stays_above_10_count,

        "average_stay": average_stay,
        "median_stay": median_stay,
        "standard_deviation": standard_deviation,
        "minimum_stay": minimum_stay,
        "maximum_stay": maximum_stay,
        "average_medications": average_medications,

        "short_stays": short_stays,
        "medium_stays": medium_stays,
        "long_stays": long_stays,

        "early_readmissions": early_readmissions,
        "not_readmitted": not_readmitted,
    }

    return render(
        request,
        "analytics/numpy_analysis.html",
        context
    )
