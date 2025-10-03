import pandas as pd

# Load the dataset
df = pd.read_csv('ev_charging_dataset.csv')

# Create new feature: Energy Needed
df['Energy_Needed_kWh'] = df['Battery_Capacity_kWh'] * (1 - df['State_of_Charge_%'] / 100)

# 🔍 Print all column names to confirm spelling
print("\n ♦ All column names:")
print(df.columns.tolist())

# Create new feature: Charging Load
df['Charging_Time_hr'] = df['Time_Spent_Charging_mins'] / 60  # Convert minutes to hours
df['Charging_Load_kW'] = df['Energy_Needed_kWh'] / df['Charging_Time_hr']


# Preview the new column
print("\n ♦ Charging Load preview:")
print(df[['Energy_Needed_kWh', 'Charging_Time_hr', 'Charging_Load_kW']].head())

# Preview the new column
print("\n ♦ Energy Needed preview:")
print(df[['Battery_Capacity_kWh', 'State_of_Charge_%', 'Energy_Needed_kWh']].head())

# Show the first few rows
print("\n ♦ First 5 rows of the dataset:")
print(df.head())

# Show column names and data types
print("\n ♦ Column names and data types:")
print(df.dtypes)

# Check for missing values
print("\n ♦ Missing values in each column:")
print(df.isnull().sum())

# Show basic statistics
print("\n ♦ Summary statistics:")
print(df.describe())
