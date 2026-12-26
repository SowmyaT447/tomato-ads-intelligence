
import duckdb

con = duckdb.connect("database/tomato_ads.duckdb")

with open("sql/04_data_quality_tests.sql", "r") as file:
    sql_code = file.read()

# Each SELECT statement is executed separately
statements = [
    statement.strip()
    for statement in sql_code.split(";")
    if statement.strip()
]

print("\nDATA QUALITY TEST RESULTS")
print("=========================")

all_passed = True

for statement in statements:
    result = con.execute(statement).fetchone()

    test_name = result[0]
    failed_records = result[1]

    status = "PASS" if failed_records == 0 else "FAIL"

    print(
        f"{status}: {test_name} "
        f"| Failed records: {failed_records:,}"
    )

    if failed_records != 0:
        all_passed = False

print("\nFINAL RESULT:")

if all_passed:
    print("ALL DATA QUALITY TESTS PASSED!")
else:
    print("SOME TESTS FAILED. INVESTIGATION REQUIRED.")

con.close()
