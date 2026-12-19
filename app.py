
from pathlib import Path
from io import BytesIO
import hashlib

import pandas as pd
import streamlit as st

from modules.data_loader import load_dataset

from modules.data_analyzer import (
    normalize_data,
    automatic_cleaning,
    detect_outliers
)

from modules.cleaning_report import generate_cleaning_report


# --------------------------------------------------
# DATA QUALITY HIGHLIGHTING
# --------------------------------------------------

def highlight_data_quality(df):

    styles = pd.DataFrame(
        "",
        index=df.index,
        columns=df.columns
    )

    # 1. Highlight duplicate rows in blue.
    duplicate_mask = df.duplicated(keep=False)

    styles.loc[duplicate_mask, :] = (
        "background-color: #dbeafe; color: #1e40af;"
    )

    # 2. Highlight missing / null values in yellow.
    styles = styles.mask(
        df.isnull(),
        "background-color: #fef3c7; color: #92400e;"
    )

    # 3. Highlight detected numeric outliers in red.
    for column in df.select_dtypes(include="number").columns:

        outliers, lower, upper = detect_outliers(df, column)

        if lower is not None:

            outlier_mask = (
                (df[column] < lower) |
                (df[column] > upper)
            )

            styles.loc[outlier_mask, column] = (
                "background-color: #fecaca; color: #991b1b;"
            )

    return df.style.apply(
        lambda _: styles,
        axis=None
    )


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
ICON_PATH = BASE_DIR / "assets" / "tabulytix_page_icon.png"

st.set_page_config(
    page_title="Tabulytix | Data Cleaning",
    page_icon=str(ICON_PATH),
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    .main-title {
        color: #3980ff;
        font-size: 42px;
        font-weight: 800;
    }

    div[data-testid="stDownloadButton"] button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PROJECT HEADER
# --------------------------------------------------

col1, col2 = st.columns(
    [0.65, 5],
    gap="small",
    vertical_alignment="center"
)

with col1:
    if ICON_PATH.exists():
        st.image(str(ICON_PATH), width=160)

with col2:
    st.markdown("""
    <h1 style="font-size:42px; margin:0; color:#3980ff;">
        TABULYTIX
    </h1>
    <h3 style="margin:3px 0 5px 0;">
        Smart Data Cleaning Platform
    </h3>
    <p style="color:#999999; margin:0;">
        Transform raw data into clean, reliable datasets.
    </p>
    """, unsafe_allow_html=True)

st.divider()


# --------------------------------------------------
# DATASET UPLOAD
# --------------------------------------------------

st.header("Select Your Dataset")

st.write(
    "Upload your CSV or Excel file to automatically "
    "analyze and clean your data."
)

uploaded_file = st.file_uploader(
    "Upload Dataset",
    type=["csv", "xlsx"]
)


# --------------------------------------------------
# AUTOMATIC DATA CLEANING
# --------------------------------------------------

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.md5(file_bytes).hexdigest()

    signature = (
        uploaded_file.name,
        uploaded_file.size,
        file_hash,
        "cleaning_v2"
)

    if st.session_state.get("file_signature") != signature:

        original_df = load_dataset(uploaded_file)

        cleaned_df, report = automatic_cleaning(original_df)

        st.session_state.original_df = original_df.copy()
        st.session_state.auto_cleaned_df = cleaned_df.copy()
        st.session_state.cleaned_df = cleaned_df.copy()
        st.session_state.cleaning_report = report
        st.session_state.file_signature = signature
        st.session_state.normalize_columns = []

    original_df = st.session_state.original_df
    auto_cleaned_df = st.session_state.auto_cleaned_df
    cleaned_df = st.session_state.cleaned_df
    report = st.session_state.cleaning_report


    # --------------------------------------------------
    # 1. ORIGINAL DATASET
    # --------------------------------------------------

    st.header("1. Original Dataset")

    st.write(
        "Data quality indicators identify missing values, "
        "duplicate rows and numerical outliers."
    )

    st.dataframe(
        highlight_data_quality(original_df),
        use_container_width=True,
        height=400
    )

    st.subheader("Data Quality Indicators")

    legend1, legend2, legend3 = st.columns(3)

    legend1.markdown("🟨 **Missing / Null Values**")
    legend2.markdown("🟥 **Detected Outliers**")
    legend3.markdown("🟦 **Duplicate Rows**")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", len(original_df))
    col2.metric("Total Columns", len(original_df.columns))

    col3.metric(
        "Duplicate Rows",
        report["Duplicates Found"]
    )

    st.divider()


    # --------------------------------------------------
    # 2. AUTOMATIC CLEANING REPORT
    # --------------------------------------------------

    st.header("2. Automatic Cleaning Report")

    if report.get("Marks Validation Applied", False):

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Missing Values Found",
            report["Missing Values Found"]
        )

        col2.metric(
            "Duplicates Removed",
            report["Duplicates Found"]
        )

        col3.metric(
            "Invalid Marks Corrected",
            report["Invalid Marks"]
        )

        col4.metric(
            "Rows After Cleaning",
            report["Final Rows"]
        )

        st.info(
            "Marks validation checks values between 0 and 100."
        )

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Missing Values Found",
            report["Missing Values Found"]
        )

        col2.metric(
            "Duplicates Removed",
            report["Duplicates Found"]
        )

        col3.metric(
            "Rows After Cleaning",
            report["Final Rows"]
        )

    st.subheader("Cleaning Summary")

    summary_col1, summary_col2, summary_col3 = st.columns(3)

    summary_col1.metric(
        "Final Missing Values",
        report["Final Missing Values"]
    )

    summary_col2.metric(
        "Final Duplicate Rows",
        report["Final Duplicates"]
    )

    summary_col3.metric(
        "Rows Removed",
        report["Original Rows"] - report["Final Rows"]
    )

    if report["Categorical Columns Using Unknown"]:

        st.warning(
            "Unknown was used for missing values in: "
            + ", ".join(
                report["Categorical Columns Using Unknown"]
            )
        )


    # --------------------------------------------------
    # OUTLIER DETECTION REPORT
    # --------------------------------------------------

    st.subheader("Outlier Detection Report")

    outlier_data = pd.DataFrame(
        list(report["Outliers Detected"].items()),
        columns=["Column", "Detected Outliers"]
    )

    if not outlier_data.empty:

        st.dataframe(
            outlier_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No numeric columns available.")

    st.info(
        "Outliers are detected and reported but are not "
        "automatically modified."
    )

    st.divider()


    # --------------------------------------------------
    # 3. CLEANED DATASET
    # --------------------------------------------------

    st.header("3. Cleaned Dataset")

    st.dataframe(
        cleaned_df,
        use_container_width=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Final Rows", len(cleaned_df))

    col2.metric(
        "Remaining Missing Values",
        int(cleaned_df.isnull().sum().sum())
    )

    col3.metric(
        "Remaining Duplicates",
        int(cleaned_df.duplicated().sum())
    )

    st.divider()


    # --------------------------------------------------
    # 4. BEFORE AND AFTER COMPARISON
    # --------------------------------------------------

    st.header("4. Before and After Comparison")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Before Cleaning")

        st.dataframe(
            highlight_data_quality(original_df),
            use_container_width=True
        )

    with col2:

        st.subheader("After Cleaning")

        st.dataframe(
            cleaned_df,
            use_container_width=True
        )

    st.divider()


    # --------------------------------------------------
    # 5. OPTIONAL NORMALIZATION
    # --------------------------------------------------

    st.header("5. Optional Data Normalization")

    st.write(
        "Normalization is optional. Select only the numerical "
        "columns you want to scale."
    )

    numeric_columns = auto_cleaned_df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns:

        selected_columns = st.multiselect(
            "Select columns to normalize",
            numeric_columns,
            key="normalize_columns"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Normalize Selected Columns",
                use_container_width=True
            ):

                if selected_columns:

                    st.session_state.cleaned_df = normalize_data(
                        auto_cleaned_df.copy(),
                        selected_columns
                    )

                    st.success(
                        "Selected columns normalized successfully!"
                    )

                    st.rerun()

                else:
                    st.warning("Select at least one column.")

        with col2:

            if st.button(
                "Reset Normalization",
                use_container_width=True
            ):

                st.session_state.cleaned_df = auto_cleaned_df.copy()

                st.success(
                    "Dataset restored to automatically cleaned values."
                )

                st.rerun()

    else:
        st.info("No numeric columns available.")

    st.divider()


    # --------------------------------------------------
    # 6. DOWNLOAD CLEANED DATASET
    # --------------------------------------------------

    st.header("6. Download Cleaned Dataset")

    final_df = st.session_state.cleaned_df.copy()

    col1, col2 = st.columns(2)

    with col1:

        csv_data = final_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="tabulytix_cleaned_data.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        excel_buffer = BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            final_df.to_excel(
                writer,
                index=False,
                sheet_name="Cleaned Data"
            )

        st.download_button(
            "Download Excel",
            data=excel_buffer.getvalue(),
            file_name="tabulytix_cleaned_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


    # --------------------------------------------------
    # 7. DOWNLOAD CLEANING REPORT
    # --------------------------------------------------

    st.divider()

    report_file = generate_cleaning_report(report)

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.subheader("7. Download Cleaning Report")

        st.download_button(
            "Download Cleaning Report (Excel)",
            data=report_file,
            file_name="tabulytix_cleaning_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


else:

    st.info("Upload a dataset to begin automatic cleaning.")
