
import pandas as pd
from pathlib import Path

data_folder = Path("data/raw")

for file in sorted(data_folder.glob("*.csv")):

    df = pd.read_csv(file)

    print("\n" + "=" * 60)
    print("DATASET:", file.name)

    # Total rows and columns
    print("\nTotal rows:", len(df))
    print("Total columns:", len(df.columns))

    # Count missing values in each column
    print("\nMissing values:")
    print(df.isnull().sum())

    # Count completely duplicated rows
    print("\nDuplicate rows:", df.duplicated().sum())
