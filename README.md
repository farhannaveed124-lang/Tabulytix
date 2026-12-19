Tabulytix – Smart Data Cleaning Platform

Tabulytix is a Python-based data cleaning platform built with Streamlit. 
It helps users upload datasets, analyze data quality, clean inconsistencies, and download processed datasets.

Features

- Dataset Upload: Upload CSV and Excel files.
- Data Analysis: Identify missing values and duplicate records.
- Duplicate Removal: Remove duplicate rows.
- Missing Value Handling: Handle missing values using Mean, Median, and other supported methods.
- Outlier Detection: Identify potential outliers.
- Data Normalization: Normalize numerical data.
- Cleaning Report:Review data cleaning results.
- Export: Download cleaned datasets.

Tech Stack

- Python
- Streamlit
- Pandas
- NumPy

Project Structure

Tabulytix/
├── app.py
├── modules/
│   ├── data_loader.py
│   ├── data_analyzer.py
│   ├── data_cleaner.py
│   └── cleaning_report.py
├── assets/
├── sample_data/
├── requirements.txt
└── README.md

Installation

1. Clone the repository:

git clone https://github.com/farhannaveed124-lang/Tabulytix.git
cd Tabulytix


2. Install dependencies:

pip install -r requirements.txt


3. Run the application:

streamlit run app.py

Developer

Mohammad Farhan Naveed

GitHub: [@farhannaveed124-lang](https://github.com/farhannaveed124-lang)

---

Tabulytix – Making data cleaning simpler and smarter.*