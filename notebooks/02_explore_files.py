
from pathlib import Path

# Find the data folder inside our project
data_folder = Path("data")

# Display all CSV files inside the data folder
csv_files = list(data_folder.rglob("*.csv"))

print("CSV files found:", len(csv_files))

print("\nOur dataset files:")

for file in csv_files:
    print(file)
