import pandas as pd
def load_dataset(sample_data):
    if sample_data.name.lower().endswith(".csv"):
        df = pd.read_csv(sample_data)
        return df
    elif sample_data.name.lower().endswith(".xlsx"):
        df = pd.read_excel(sample_data, engine = "openpyxl")
        return df
    else:
        return "No Data is selected"
