# import pandas as pd

# # Load the dataset
# df = pd.read_csv('ev_charging_dataset.csv')

# # Show total number of columns
# print(f"🔢 Total columns: {len(df.columns)}")

# # Print all column names
# print("📋 Column names:")
# for col in df.columns:
#     print(f"- {col}")
import pandas as pd

# Load the dataset
df = pd.read_csv('ev_charging_dataset.csv')

# Show total number of columns
print(f"🔢 Total columns: {len(df.columns)}")

# Print all column names
print("📋 Column names:")
for col in df.columns:
    print(f"- {col}")

# Show data types
print("\n🧠 Column data types:")
print(df.dtypes)

# Show columns with text (object type)
print("\n🔍 Columns with text values (need encoding or removal):")
for col in df.columns:
    if df[col].dtype == 'object':
        print(f"- {col}")

