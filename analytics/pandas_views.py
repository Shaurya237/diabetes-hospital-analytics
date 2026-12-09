
import pandas as pd

from io import StringIO
from pathlib import Path
from django.shortcuts import render


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "cleaned_diabetes_data.csv"


def pandas_analysis(request):

    # 1. DATAFRAME CREATION AND CSV HANDLING
    df = pd.read_csv(DATASET_PATH)

    selected_columns = [
        "encounter_id",
        "age",
        "time_in_hospital",
        "num_medications",
        "readmitted",
    ]

    sample_df = pd.DataFrame(df[selected_columns].head(5))

    # 2. DATAFRAME INSPECTION
    dataframe_shape = df.shape
    total_rows = df.shape[0]
    total_columns = df.shape[1]
    column_names = df.columns.tolist()
    data_types = [
        {"column": column, "dtype": str(dtype)}
        for column, dtype in df.dtypes.items()
    ]

    head_records = df[selected_columns].head(5).to_dict(
        orient="records"
    )

    tail_records = df[selected_columns].tail(5).to_dict(
        orient="records"
    )

    info_buffer = StringIO()
    df.info(buf=info_buffer)
    dataframe_info = info_buffer.getvalue()

    describe_records = (
        df[["time_in_hospital", "num_medications", "num_lab_procedures"]]
        .describe()
        .round(2)
        .reset_index()
        .rename(columns={"index": "statistic"})
        .to_dict(orient="records")
    )

    # 3. DATAFRAME SELECTION AND INDEXING
    selected_record = df.loc[
        0, ["age", "time_in_hospital", "readmitted"]
    ].to_dict()

    first_record = df.iloc[0][selected_columns].to_dict()

    selected_age_groups = df["age"].unique().tolist()

    # 4. FILTERING AND LOGICAL OPERATIONS
    long_stays = df[df["time_in_hospital"] >= 7]

    early_readmissions = df[df["readmitted"] == "<30"]

    long_stay_many_medicines = df[
        (df["time_in_hospital"] >= 7)
        & (df["num_medications"] >= 10)
    ]

    not_early_readmitted = df[df["readmitted"] != "<30"]

    # 5. ARITHMETIC OPERATIONS
    df["medications_per_day"] = (
        df["num_medications"] / df["time_in_hospital"]
    ).round(2)

    average_medications_per_day = round(
        float(df["medications_per_day"].mean()), 2
    )

    # 6. GROUPING AND AGGREGATION
    readmission_group = (
        df.groupby("readmitted", observed=True)
        .agg(
            total_encounters=("encounter_id", "count"),
            average_stay=("time_in_hospital", "mean"),
            average_medications=("num_medications", "mean"),
        )
        .round(2)
        .reset_index()
    )

    readmission_group_records = readmission_group.to_dict(
        orient="records"
    )

    # 7. PIVOT TABLE
    pivot = pd.pivot_table(
        df,
        index="age",
        columns="readmitted",
        values="encounter_id",
        aggfunc="count",
        fill_value=0,
        observed=True,
    )

    pivot = pivot.reset_index()
    pivot_records = pivot.to_dict(orient="records")
    pivot_columns = pivot.columns.tolist()

    # 8. CROSS TABULATION
    cross_tab = pd.crosstab(
        df["age"],
        df["readmitted"]
    )

    cross_tab = cross_tab.reset_index()
    cross_tab_records = cross_tab.to_dict(orient="records")
    cross_tab_columns = cross_tab.columns.tolist()

    # 9. MISSING DATA HANDLING
    missing_values = df.isnull().sum()

    missing_records = [
        {
            "column": column,
            "missing_count": int(count),
        }
        for column, count in missing_values.items()
        if count > 0
    ]

    total_missing_values = int(missing_values.sum())

    # Demonstration of fillna() on a small example DataFrame
    missing_demo = pd.DataFrame({
        "example_value": [10, None, 30]
    })

    filled_demo = missing_demo.fillna(0)

    fillna_before = missing_demo["example_value"].isnull().sum()
    fillna_after = filled_demo["example_value"].isnull().sum()

    # Demonstration of dropna() on the same example
    dropped_demo = missing_demo.dropna()
    dropna_remaining = len(dropped_demo)

    context = {
        "total_encounters": len(df),
        "dataframe_shape": dataframe_shape,
        "total_rows": total_rows,
        "total_columns": total_columns,
        "column_names": column_names,
        "data_types": data_types,
        "head_records": head_records,
        "tail_records": tail_records,
        "dataframe_info": dataframe_info,
        "describe_records": describe_records,
        "selected_record": selected_record,
        "first_record": first_record,
        "selected_age_groups": selected_age_groups,

        "long_stay_count": len(long_stays),
        "early_readmission_count": len(early_readmissions),
        "long_stay_many_medicines_count": len(
            long_stay_many_medicines
        ),
        "not_early_readmitted_count": len(not_early_readmitted),

        "average_medications_per_day": average_medications_per_day,

        "readmission_group_records": readmission_group_records,

        "pivot_columns": pivot_columns,
        "pivot_records": pivot_records,

        "cross_tab_columns": cross_tab_columns,
        "cross_tab_records": cross_tab_records,

        "missing_records": missing_records,
        "total_missing_values": total_missing_values,
        "fillna_before": int(fillna_before),
        "fillna_after": int(fillna_after),
        "dropna_remaining": dropna_remaining,
    }

    return render(
        request,
        "analytics/pandas_analysis.html",
        context
    )
