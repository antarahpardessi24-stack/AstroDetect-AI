
import lightkurve as lk

TARGETS = [6462874, 4815520, 5026023]

for kepid in TARGETS:

    print("\n" + "=" * 65)
    print(f"KIC {kepid}")

    search_result = lk.search_lightcurve(
        f"KIC {kepid}",
        mission="Kepler",
        author="Kepler",
        exptime=1800
    )

    print("Available products:", len(search_result))

    if len(search_result) == 0:
        print("No Kepler products found.")
        continue

    print("\nAvailable product table:")
    print(search_result.table)

    print("\nTable columns:")
    print(search_result.table.colnames)

    print("\nAvailable quarters:")
    for row in search_result.table:
        print(row["mission"])

print("\nKepler product inspection completed.")
