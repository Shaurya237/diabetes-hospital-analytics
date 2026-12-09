
import base64
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from django.shortcuts import render


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"


def create_chart(figure):
    buffer = BytesIO()
    figure.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)

    image_data = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    plt.close(figure)
    return image_data


def visualization_gallery(request):

    df = pd.read_csv(DATASET_PATH)

    # 1. PIE CHART: Readmission distribution
    readmission_counts = (
        df["readmitted"]
        .value_counts()
        .reindex(["NO", "<30", ">30"], fill_value=0)
    )

    fig1, ax1 = plt.subplots(figsize=(7, 5))

    ax1.pie(
        readmission_counts.values,
        labels=["Not Readmitted", "Within 30 Days", "After 30 Days"],
        autopct="%1.1f%%",
        startangle=90
    )

    ax1.set_title("Readmission Distribution")
    ax1.axis("equal")

    pie_chart = create_chart(fig1)

    # 2. HEATMAP: Correlation between numerical variables
    numerical_columns = [
        "time_in_hospital",
        "num_lab_procedures",
        "num_procedures",
        "num_medications",
        "number_diagnoses",
    ]

    correlation = df[numerical_columns].corr()

    fig2, ax2 = plt.subplots(figsize=(8, 6))

    heatmap = ax2.imshow(
        correlation,
        cmap="coolwarm",
        vmin=-1,
        vmax=1
    )

    ax2.set_xticks(range(len(numerical_columns)))
    ax2.set_yticks(range(len(numerical_columns)))

    ax2.set_xticklabels(numerical_columns, rotation=35, ha="right")
    ax2.set_yticklabels(numerical_columns)

    for i in range(len(numerical_columns)):
        for j in range(len(numerical_columns)):
            ax2.text(
                j, i,
                f"{correlation.iloc[i, j]:.2f}",
                ha="center",
                va="center"
            )

    ax2.set_title("Correlation Heatmap of Hospital Data")
    fig2.colorbar(heatmap, ax=ax2, label="Correlation")

    fig2.tight_layout()
    heatmap_chart = create_chart(fig2)

    # 3. HISTOGRAM: Hospital stay distribution
    fig3, ax3 = plt.subplots(figsize=(8, 5))

    ax3.hist(
        df["time_in_hospital"],
        bins=14,
        edgecolor="black"
    )

    ax3.set_title("Distribution of Hospital Stay Duration")
    ax3.set_xlabel("Hospital Stay (Days)")
    ax3.set_ylabel("Number of Encounters")

    fig3.tight_layout()
    histogram_chart = create_chart(fig3)

    # 4. SCATTERPLOT: Hospital stay vs medications
    scatter_data = df.sample(
        n=min(2500, len(df)),
        random_state=42
    )

    fig4, ax4 = plt.subplots(figsize=(8, 5))

    ax4.scatter(
        scatter_data["time_in_hospital"],
        scatter_data["num_medications"],
        alpha=0.35
    )

    ax4.set_title("Hospital Stay vs Number of Medications")
    ax4.set_xlabel("Hospital Stay (Days)")
    ax4.set_ylabel("Number of Medications")

    fig4.tight_layout()
    scatter_chart = create_chart(fig4)

    # 5. BOXPLOT: Hospital stay by readmission status
    boxplot_data = [
        df.loc[df["readmitted"] == status, "time_in_hospital"]
        for status in ["NO", "<30", ">30"]
    ]

    fig5, ax5 = plt.subplots(figsize=(8, 5))

    ax5.boxplot(
        boxplot_data,
        tick_labels=[
            "Not Readmitted",
            "Within 30 Days",
            "After 30 Days"
        ],
        showfliers=False
    )

    ax5.set_title("Hospital Stay by Readmission Status")
    ax5.set_xlabel("Readmission Status")
    ax5.set_ylabel("Hospital Stay (Days)")

    fig5.tight_layout()
    boxplot_chart = create_chart(fig5)

    context = {
        "total_encounters": len(df),
        "pie_chart": pie_chart,
        "heatmap_chart": heatmap_chart,
        "histogram_chart": histogram_chart,
        "scatter_chart": scatter_chart,
        "boxplot_chart": boxplot_chart,
    }

    return render(
        request,
        "analytics/visualization_gallery.html",
        context
    )
