
import pandas as pd
from io import BytesIO


def generate_cleaning_report(report):

    report_data = {
        "Metric": [
            "Original Rows",
            "Final Rows",
            "Duplicates Found",
            "Missing Values Found",
            "Invalid Marks Corrected",
            "Final Missing Values",
            "Final Duplicates",
        ],
        "Value": [
            report["Original Rows"],
            report["Final Rows"],
            report["Duplicates Found"],
            report["Missing Values Found"],
            report["Invalid Marks"],
            report["Final Missing Values"],
            report["Final Duplicates"],
        ]
    }

    summary_df = pd.DataFrame(report_data)

    outlier_df = pd.DataFrame(
        list(report["Outliers Detected"].items()),
        columns=["Column", "Detected Outliers"]
    )

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        summary_df.to_excel(
            writer,
            index=False,
            sheet_name="Cleaning Summary"
        )

        outlier_df.to_excel(
            writer,
            index=False,
            sheet_name="Outlier Report"
        )

    return excel_buffer.getvalue()
