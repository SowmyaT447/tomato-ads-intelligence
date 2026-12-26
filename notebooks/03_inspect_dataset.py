
import pandas as pd
from pathlib import Path

# Find the folder containing our CSV files
data_folder = Path("data/raw")

# Read each CSV file one by one
for file in data_folder.glob("*.csv"):

    print("\n" + "=" * 60)
    print("FILE NAME:", file.name)

    # Load the file into a DataFrame
    df = pd.read_csv(file)

    # Display the number of rows and columns
    print("Rows and columns:", df.shape)

    # Display column names
    print("\nColumn names:")
    print(df.columns.tolist())

    # Display the first 3 records
    print("\nFirst 3 records:")
    print(df.head(3))
