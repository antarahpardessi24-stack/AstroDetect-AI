
import lightkurve as lk

kepid = 11192998

print(f"\n===== PRODUCT DETAILS FOR KIC {kepid} =====")

search_result = lk.search_lightcurve(
    f"KIC {kepid}",
    mission="Kepler"
)

table = search_result.table

columns_to_show = [
    "author",
    "exptime",
    "sequence_number",
    "productSubGroupDescription",
    "productFilename"
]

available_columns = [
    column for column in columns_to_show
    if column in table.colnames
]

# Convert Astropy table into a Pandas DataFrame
products_df = table[available_columns].to_pandas()

print("\nAvailable product details:")
print(products_df.to_string(index=False))

print("\nTotal products:", len(products_df))

print("\nAvailable authors:")
print(products_df["author"].value_counts(dropna=False))

print("\nAvailable exposure times:")
print(products_df["exptime"].value_counts(dropna=False))
