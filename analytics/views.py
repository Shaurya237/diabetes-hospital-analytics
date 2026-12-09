
import base64
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from django.core.paginator import Paginator
from django.shortcuts import render


# Locate the cleaned dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"


def load_dataset():
    """Load the cleaned hospital dataset using Pandas."""
    return pd.read_csv(DATASET_PATH)


def create_chart(figure):
    """Convert a Matplotlib chart into an image for the webpage."""
    buffer = BytesIO()
    figure.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)

    image_data = base64.b64encode(buffer.getvalue()).decode("utf-8")
    plt.close(figure)

    return image_data


def home(request):

    df = load_dataset()

    total_encounters = len(df)

    readmitted_within_30 = (df["readmitted"] == "<30").sum()
    readmitted_after_30 = (df["readmitted"] == ">30").sum()
    not_readmitted = (df["readmitted"] == "NO").sum()

    print("\n========== PANDAS DATA ANALYSIS ==========")
    print("Total encounters:", total_encounters)
    print("Readmitted within 30 days:", readmitted_within_30)
    print("Readmitted after 30 days:", readmitted_after_30)
    print("Not readmitted:", not_readmitted)
    print("==========================================\n")

    context = {
        "total_encounters": total_encounters,
        "readmitted_within_30": readmitted_within_30,
        "readmitted_after_30": readmitted_after_30,
        "not_readmitted": not_readmitted,
    }

    return render(request, "analytics/index.html", context)


def patient_explorer(request):

    df = load_dataset()

    search = request.GET.get("search", "").strip()
    readmission_filter = request.GET.get("readmitted", "")
    age_filter = request.GET.get("age", "")

    if search:
        patient_match = df["patient_nbr"].astype(str).str.contains(
            search, regex=False, na=False
        )

        encounter_match = df["encounter_id"].astype(str).str.contains(
            search, regex=False, na=False
        )

        df = df[patient_match | encounter_match]

    if readmission_filter in ["NO", "<30", ">30"]:
        df = df[df["readmitted"] == readmission_filter]

    if age_filter:
        df = df[df["age"] == age_filter]

    columns = [
        "encounter_id",
        "patient_nbr",
        "age",
        "time_in_hospital",
        "num_medications",
        "readmitted",
    ]

    display_df = df[columns].copy()
    records = display_df.to_dict(orient="records")

    paginator = Paginator(records, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    all_age_groups = sorted(
        load_dataset()["age"].dropna().unique()
    )

    context = {
        "page_obj": page_obj,
        "search": search,
        "readmitted": readmission_filter,
        "selected_age": age_filter,
        "age_groups": all_age_groups,
        "total_results": len(display_df),
    }

    print("\n========== PATIENT DATA EXPLORER ==========")
    print("Search:", search)
    print("Readmission filter:", readmission_filter)
    print("Age filter:", age_filter)
    print("Matching encounters:", len(display_df))
    print("===========================================\n")

    return render(request, "analytics/patient_explorer.html", context)


def readmission_analysis(request):

    df = load_dataset()

    readmission_counts = df["readmitted"].value_counts()

    not_readmitted = int(readmission_counts.get("NO", 0))
    readmitted_within_30 = int(readmission_counts.get("<30", 0))
    readmitted_after_30 = int(readmission_counts.get(">30", 0))

    total_encounters = len(df)

    early_readmission_rate = (
        readmitted_within_30 / total_encounters
    ) * 100

    any_readmission_rate = (
        (readmitted_within_30 + readmitted_after_30)
        / total_encounters
    ) * 100

    hospital_stays = df["time_in_hospital"].to_numpy()
    medications = df["num_medications"].to_numpy()

    average_stay = round(float(np.mean(hospital_stays)), 2)
    median_stay = round(float(np.median(hospital_stays)), 2)
    stay_std = round(float(np.std(hospital_stays)), 2)
    average_medications = round(float(np.mean(medications)), 2)

    categories = [
        "Not Readmitted",
        "Within 30 Days",
        "After 30 Days",
    ]

    values = [
        not_readmitted,
        readmitted_within_30,
        readmitted_after_30,
    ]

    fig1, ax1 = plt.subplots(figsize=(8, 5))
    bars = ax1.bar(categories, values)

    ax1.set_title("Hospital Readmission Distribution")
    ax1.set_xlabel("Readmission Status")
    ax1.set_ylabel("Number of Encounters")
    ax1.tick_params(axis="x", rotation=10)
    ax1.bar_label(bars, fmt="%.0f", padding=3)

    fig1.tight_layout()
    distribution_chart = create_chart(fig1)

    age_analysis = (
        df.groupby("age", observed=True)
        .agg(
            total_encounters=("readmitted", "size"),
            early_readmissions=(
                "readmitted",
                lambda values: (values == "<30").sum()
            ),
        )
        .reset_index()
    )

    age_analysis["readmission_rate"] = (
        age_analysis["early_readmissions"]
        / age_analysis["total_encounters"]
    ) * 100

    age_analysis = age_analysis.sort_values("age")

    fig2, ax2 = plt.subplots(figsize=(9, 5))
    bars = ax2.bar(
        age_analysis["age"],
        age_analysis["readmission_rate"]
    )

    ax2.set_title("Early Readmission Rate by Age Group")
    ax2.set_xlabel("Age Group")
    ax2.set_ylabel("Readmission Rate (%)")
    ax2.tick_params(axis="x", rotation=35)
    ax2.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)

    fig2.tight_layout()
    age_chart = create_chart(fig2)

    context = {
        "total_encounters": total_encounters,
        "not_readmitted": not_readmitted,
        "readmitted_within_30": readmitted_within_30,
        "readmitted_after_30": readmitted_after_30,
        "early_readmission_rate": round(early_readmission_rate, 2),
        "any_readmission_rate": round(any_readmission_rate, 2),
        "average_stay": average_stay,
        "median_stay": median_stay,
        "stay_std": stay_std,
        "average_medications": average_medications,
        "distribution_chart": distribution_chart,
        "age_chart": age_chart,
    }

    print("\n========== READMISSION ANALYSIS ==========")
    print("Total encounters:", total_encounters)
    print("Early readmission rate:", round(early_readmission_rate, 2), "%")
    print("Any readmission rate:", round(any_readmission_rate, 2), "%")
    print("Average hospital stay:", average_stay, "days")
    print("Median hospital stay:", median_stay, "days")
    print("Average medications:", average_medications)
    print("==========================================\n")

    return render(
        request,
        "analytics/readmission_analysis.html",
        context
    )


def treatment_analysis(request):

    df = load_dataset()

    # Insulin treatment analysis
    insulin_counts = df["insulin"].value_counts()

    insulin_labels = ["No", "Steady", "Up", "Down"]
    insulin_values = [
        int(insulin_counts.get(label, 0))
        for label in insulin_labels
    ]

    insulin_analysis = (
        df.groupby("insulin", observed=True)
        .agg(
            total_encounters=("readmitted", "size"),
            early_readmissions=(
                "readmitted",
                lambda values: (values == "<30").sum()
            ),
        )
        .reset_index()
    )

    insulin_analysis["early_rate"] = (
        insulin_analysis["early_readmissions"]
        / insulin_analysis["total_encounters"]
    ) * 100

    # Medication change analysis
    change_counts = df["change"].value_counts()

    medication_change_yes = int(change_counts.get("Ch", 0))
    medication_change_no = int(change_counts.get("No", 0))

    # Diabetes medication usage
    medication_columns = [
        "metformin",
        "repaglinide",
        "nateglinide",
        "chlorpropamide",
        "glimepiride",
        "glipizide",
        "glyburide",
        "pioglitazone",
        "rosiglitazone",
        "acarbose",
        "miglitol",
        "tolazamide",
    ]

    available_columns = [
        column for column in medication_columns
        if column in df.columns
    ]

    medication_usage = {}

    for column in available_columns:
        active_count = int((df[column] != "No").sum())
        medication_usage[column] = active_count

    medication_series = pd.Series(medication_usage).sort_values(
        ascending=False
    )

    top_medications = medication_series.head(10)

    # NumPy statistical analysis
    insulin_array = df["insulin"].to_numpy()
    medication_array = df["num_medications"].to_numpy()

    insulin_encounters = np.count_nonzero(
        np.isin(insulin_array, ["Steady", "Up", "Down"])
    )

    insulin_percentage = (
        insulin_encounters / len(df)
    ) * 100

    average_medications = float(np.mean(medication_array))
    medication_median = float(np.median(medication_array))

    # Chart 1: Insulin distribution
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    bars = ax1.bar(insulin_labels, insulin_values)

    ax1.set_title("Insulin Treatment Distribution")
    ax1.set_xlabel("Insulin Treatment")
    ax1.set_ylabel("Number of Encounters")
    ax1.bar_label(bars, padding=3)

    fig1.tight_layout()
    insulin_chart = create_chart(fig1)

    # Chart 2: Early readmission by insulin treatment
    fig2, ax2 = plt.subplots(figsize=(8, 5))
    bars = ax2.bar(
        insulin_analysis["insulin"],
        insulin_analysis["early_rate"]
    )

    ax2.set_title("Early Readmission Rate by Insulin Treatment")
    ax2.set_xlabel("Insulin Treatment")
    ax2.set_ylabel("Early Readmission Rate (%)")
    ax2.bar_label(bars, fmt="%.2f%%", padding=3)

    fig2.tight_layout()
    insulin_readmission_chart = create_chart(fig2)

    # Chart 3: Diabetes medication usage
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    bars = ax3.bar(
        top_medications.index,
        top_medications.values
    )

    ax3.set_title("Most Frequently Used Diabetes Medications")
    ax3.set_xlabel("Medication")
    ax3.set_ylabel("Number of Encounters")
    ax3.tick_params(axis="x", rotation=40)
    ax3.bar_label(bars, padding=3, fontsize=8)

    fig3.tight_layout()
    medication_chart = create_chart(fig3)

    # Chart 4: Medication change distribution
    fig4, ax4 = plt.subplots(figsize=(7, 5))

    change_labels = ["No Change", "Changed"]
    change_values = [
        medication_change_no,
        medication_change_yes,
    ]

    bars = ax4.bar(change_labels, change_values)

    ax4.set_title("Diabetes Medication Change Distribution")
    ax4.set_ylabel("Number of Encounters")
    ax4.bar_label(bars, padding=3)

    fig4.tight_layout()
    change_chart = create_chart(fig4)

    context = {
        "total_encounters": len(df),
        "insulin_encounters": int(insulin_encounters),
        "insulin_percentage": round(insulin_percentage, 2),
        "average_medications": round(average_medications, 2),
        "medication_median": round(medication_median, 2),
        "medication_change_yes": medication_change_yes,
        "medication_change_no": medication_change_no,
        "insulin_chart": insulin_chart,
        "insulin_readmission_chart": insulin_readmission_chart,
        "medication_chart": medication_chart,
        "change_chart": change_chart,
    }

    print("\n========== TREATMENT ANALYSIS ==========")
    print("Total encounters:", len(df))
    print("Insulin encounters:", insulin_encounters)
    print("Insulin usage percentage:", round(insulin_percentage, 2), "%")
    print("Medication changes:", medication_change_yes)
    print("No medication changes:", medication_change_no)
    print("Average number of medications:", round(average_medications, 2))
    print("========================================\n")

    return render(
        request,
        "analytics/treatment_analysis.html",
        context
    )


def hospital_stay_analysis(request):

    df = load_dataset()

    # -----------------------------------------
    # 1. NUMPY: HOSPITAL STAY STATISTICS
    # -----------------------------------------

    hospital_stays = df["time_in_hospital"].to_numpy()

    average_stay = round(float(np.mean(hospital_stays)), 2)
    median_stay = round(float(np.median(hospital_stays)), 2)
    stay_std = round(float(np.std(hospital_stays)), 2)
    longest_stay = int(np.max(hospital_stays))

    short_stays = int(np.count_nonzero(hospital_stays <= 3))

    short_stay_percentage = round(
        (short_stays / len(hospital_stays)) * 100, 2
    )

    # -----------------------------------------
    # 2. PANDAS: GROUP HOSPITAL STAYS
    # -----------------------------------------

    stay_bins = [0, 3, 7, 10, 14]
    stay_labels = ["1-3 Days", "4-7 Days", "8-10 Days", "11-14 Days"]

    df["stay_duration"] = pd.cut(
        df["time_in_hospital"],
        bins=stay_bins,
        labels=stay_labels,
        include_lowest=True
    )

    stay_distribution = (
        df["stay_duration"]
        .value_counts(sort=False)
        .reindex(stay_labels, fill_value=0)
    )

    # -----------------------------------------
    # 3. AGE-WISE AVERAGE HOSPITAL STAY
    # -----------------------------------------

    age_stay = (
        df.groupby("age", observed=True)["time_in_hospital"]
        .mean()
        .reset_index()
    )

    age_stay["time_in_hospital"] = age_stay[
        "time_in_hospital"
    ].round(2)

    age_stay = age_stay.sort_values("age")

    # -----------------------------------------
    # 4. AVERAGE STAY BY READMISSION STATUS
    # -----------------------------------------

    readmission_stay = (
        df.groupby("readmitted", observed=True)["time_in_hospital"]
        .mean()
        .reindex(["NO", "<30", ">30"])
        .dropna()
        .reset_index()
    )

    readmission_stay["time_in_hospital"] = readmission_stay[
        "time_in_hospital"
    ].round(2)

    readmission_labels = {
        "NO": "Not Readmitted",
        "<30": "Within 30 Days",
        ">30": "After 30 Days",
    }

    readmission_stay["readmission_label"] = (
        readmission_stay["readmitted"].map(readmission_labels)
    )

    # -----------------------------------------
    # 5. MEDICATIONS BY STAY DURATION
    # -----------------------------------------

    medication_stay = (
        df.groupby("stay_duration", observed=False)["num_medications"]
        .mean()
        .reindex(stay_labels)
        .fillna(0)
        .reset_index()
    )

    medication_stay["num_medications"] = medication_stay[
        "num_medications"
    ].round(2)

    # -----------------------------------------
    # 6. MATPLOTLIB: CHART 1
    # HOSPITAL STAY DISTRIBUTION
    # -----------------------------------------

    fig1, ax1 = plt.subplots(figsize=(8, 5))

    bars = ax1.bar(
        stay_distribution.index.astype(str),
        stay_distribution.values
    )

    ax1.set_title("Hospital Stay Duration Distribution")
    ax1.set_xlabel("Length of Hospital Stay")
    ax1.set_ylabel("Number of Encounters")
    ax1.bar_label(bars, padding=3)

    fig1.tight_layout()
    stay_distribution_chart = create_chart(fig1)

    # -----------------------------------------
    # 7. MATPLOTLIB: CHART 2
    # AGE-WISE AVERAGE STAY
    # -----------------------------------------

    fig2, ax2 = plt.subplots(figsize=(9, 5))

    bars = ax2.bar(
        age_stay["age"].astype(str),
        age_stay["time_in_hospital"]
    )

    ax2.set_title("Average Hospital Stay by Age Group")
    ax2.set_xlabel("Age Group")
    ax2.set_ylabel("Average Stay (Days)")
    ax2.tick_params(axis="x", rotation=35)
    ax2.bar_label(bars, fmt="%.2f", padding=3, fontsize=8)

    fig2.tight_layout()
    age_stay_chart = create_chart(fig2)

    # -----------------------------------------
    # 8. MATPLOTLIB: CHART 3
    # READMISSION AND AVERAGE STAY
    # -----------------------------------------

    fig3, ax3 = plt.subplots(figsize=(8, 5))

    bars = ax3.bar(
        readmission_stay["readmission_label"],
        readmission_stay["time_in_hospital"]
    )

    ax3.set_title("Average Hospital Stay by Readmission Status")
    ax3.set_xlabel("Readmission Status")
    ax3.set_ylabel("Average Stay (Days)")
    ax3.tick_params(axis="x", rotation=10)
    ax3.bar_label(bars, fmt="%.2f", padding=3)

    fig3.tight_layout()
    readmission_stay_chart = create_chart(fig3)

    # -----------------------------------------
    # 9. MATPLOTLIB: CHART 4
    # MEDICATIONS BY STAY DURATION
    # -----------------------------------------

    fig4, ax4 = plt.subplots(figsize=(8, 5))

    bars = ax4.bar(
        medication_stay["stay_duration"].astype(str),
        medication_stay["num_medications"]
    )

    ax4.set_title("Average Medication Count by Stay Duration")
    ax4.set_xlabel("Length of Hospital Stay")
    ax4.set_ylabel("Average Number of Medications")
    ax4.bar_label(bars, fmt="%.2f", padding=3)

    fig4.tight_layout()
    medication_stay_chart = create_chart(fig4)

    # -----------------------------------------
    # 10. SEND RESULTS TO DJANGO TEMPLATE
    # -----------------------------------------

    context = {
        "total_encounters": len(df),
        "average_stay": average_stay,
        "median_stay": median_stay,
        "stay_std": stay_std,
        "longest_stay": longest_stay,
        "short_stays": short_stays,
        "short_stay_percentage": short_stay_percentage,
        "stay_distribution_chart": stay_distribution_chart,
        "age_stay_chart": age_stay_chart,
        "readmission_stay_chart": readmission_stay_chart,
        "medication_stay_chart": medication_stay_chart,
    }

    print("\n========== HOSPITAL STAY ANALYSIS ==========")
    print("Total encounters:", len(df))
    print("Average hospital stay:", average_stay, "days")
    print("Median hospital stay:", median_stay, "days")
    print("Standard deviation:", stay_std)
    print("Longest hospital stay:", longest_stay, "days")
    print("Encounters with stays of 1-3 days:", short_stays)
    print("============================================\n")

    return render(
        request,
        "analytics/hospital_stay_analysis.html",
        context
    )
