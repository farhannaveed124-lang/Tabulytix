
import pandas as pd


def analyze_missing_values(df):
    return df.isnull().sum()


def analyze_duplicates(df):
    return df.duplicated().sum()


def remove_duplicates(df):
    return df.drop_duplicates().copy()


def handle_missing_values(df, method):
    cleaned_df = df.copy()

    if method == "Mean":
        cleaned_df = cleaned_df.fillna(
            cleaned_df.mean(numeric_only=True)
        )

    elif method == "Median":
        cleaned_df = cleaned_df.fillna(
            cleaned_df.median(numeric_only=True)
        )

    elif method == "Remove Rows":
        cleaned_df = cleaned_df.dropna()

    return cleaned_df


def detect_outliers(df, column):
    series = df[column].dropna()

    if not pd.api.types.is_numeric_dtype(series) or len(series) < 4:
        return df.iloc[0:0].copy(), None, None

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    if iqr == 0:
        return df.iloc[0:0].copy(), None, None

    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr

    outliers = df[
        (df[column] < lower_limit) |
        (df[column] > upper_limit)
    ]

    return outliers, lower_limit, upper_limit


def replace_outliers_with_median(df, column):
    cleaned_df = df.copy()

    outliers, lower_limit, upper_limit = detect_outliers(
        cleaned_df, column
    )

    if lower_limit is None:
        return cleaned_df

    median_value = cleaned_df[column].median()

    mask = (
        (cleaned_df[column] < lower_limit) |
        (cleaned_df[column] > upper_limit)
    )

    cleaned_df.loc[mask, column] = median_value

    return cleaned_df


def normalize_data(df, columns):
    cleaned_df = df.copy()

    for column in columns:
        min_value = cleaned_df[column].min()
        max_value = cleaned_df[column].max()

        if max_value != min_value:
            cleaned_df[column] = (
                cleaned_df[column] - min_value
            ) / (max_value - min_value)

    return cleaned_df


def validate_marks(df, column="Marks", maximum=100):
    cleaned_df = df.copy()

    if column not in cleaned_df.columns:
        return cleaned_df, 0

    numeric_marks = pd.to_numeric(
        cleaned_df[column],
        errors="coerce"
    )

    valid_mask = (
        numeric_marks.notna()
        & (numeric_marks >= 0)
        & (numeric_marks <= maximum)
    )

    invalid_mask = (
        cleaned_df[column].notna()
        & ~valid_mask
    )

    invalid_count = int(invalid_mask.sum())

    # Calculate median using valid marks only.
    median_value = numeric_marks[valid_mask].median()

    # Invalid values become NaN.
    cleaned_df[column] = numeric_marks.where(valid_mask)

    # Fill invalid and missing values.
    if pd.notna(median_value):
        cleaned_df[column] = cleaned_df[column].fillna(
            median_value
        )

    return cleaned_df, invalid_count


def preserve_integer_format(df):
    cleaned_df = df.copy()

    for column in cleaned_df.select_dtypes(
        include="number"
    ).columns:

        if cleaned_df[column].notna().all():
            if (cleaned_df[column] % 1 == 0).all():
                cleaned_df[column] = cleaned_df[column].astype("int64")

    return cleaned_df


def automatic_cleaning(df):
    cleaned_df = df.copy()

    marks_validation_applied = "Marks" in cleaned_df.columns

    report = {
        "Original Rows": len(df),
        "Duplicates Found": int(df.duplicated().sum()),
        "Missing Values Found": int(df.isnull().sum().sum()),
        "Outliers Detected": {},
        "Invalid Marks": 0,
        "Marks Validation Applied": marks_validation_applied,
        "Categorical Columns Using Unknown": [],
    }

    # Step 1: Remove duplicate rows.
    cleaned_df = cleaned_df.drop_duplicates().copy()

    # Step 2: Validate Marks if the column exists.
    if marks_validation_applied:
        cleaned_df, invalid_marks = validate_marks(
            cleaned_df,
            column="Marks",
            maximum=100
        )

        report["Invalid Marks"] = invalid_marks

    # Step 3: Handle missing values.
    for column in cleaned_df.columns:

        if cleaned_df[column].isnull().any():

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):

                median_value = cleaned_df[column].median()

                if pd.notna(median_value):
                    cleaned_df[column] = cleaned_df[column].fillna(
                        median_value
                    )

            else:
                mode_values = cleaned_df[column].mode(dropna=True)

                if len(mode_values) == 1:
                    cleaned_df[column] = cleaned_df[column].fillna(
                        mode_values.iloc[0]
                    )
                else:
                    cleaned_df[column] = cleaned_df[column].fillna(
                        "Unknown"
                    )

                    report["Categorical Columns Using Unknown"].append(
                        column
                    )

    # Step 4: Detect outliers without modifying them.
    for column in cleaned_df.select_dtypes(
        include="number"
    ).columns:

        outliers, lower, upper = detect_outliers(
            cleaned_df, column
        )

        report["Outliers Detected"][column] = len(outliers)

    # Step 5: Preserve integer formatting.
    cleaned_df = preserve_integer_format(cleaned_df)

    # Step 6: Generate final report.
    report["Final Rows"] = len(cleaned_df)
    report["Final Missing Values"] = int(
        cleaned_df.isnull().sum().sum()
    )
    report["Final Duplicates"] = int(
        cleaned_df.duplicated().sum()
    )

    return cleaned_df, report
