import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import LabelEncoder
import joblib

# Load the dataset
df = pd.read_csv("ev_charging_dataset.csv")

# ✅ Feature engineering
df['Charging_Time_hr'] = df['Time_Spent_Charging_mins'] / 60
df['Energy_Needed_kWh'] = df['Battery_Capacity_kWh'] * (1 - df['State_of_Charge_%'] / 100)
df['Ambient_Temperature_C'] = df['Temperature_C']

# ✅ Encode Charging_Method safely
if 'Charging_Method' in df.columns:
    df['Charging_Method'] = LabelEncoder().fit_transform(df['Charging_Method'])
else:
    df['Charging_Method'] = 1  # fallback default

# ✅ Fill missing numeric columns if needed
df['Queue_Time_mins'] = df.get('Queue_Time_mins', 0)
df['Charging_Station_Rank'] = df.get('Charging_Station_Rank', 0)

# ✅ Select input features and target
X = df[['Battery_Capacity_kWh', 'State_of_Charge_%', 'Energy_Needed_kWh',
        'Charging_Time_hr', 'Ambient_Temperature_C',
        'Charging_Method', 'Queue_Time_mins', 'Charging_Station_Rank']]

y = df['Charging_Load_kW']

# ✅ Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ✅ Train model
model = LinearRegression()
model.fit(X_train, y_train)

# ✅ Evaluate
y_pred = model.predict(X_test)
print("♦ R² Score:", round(r2_score(y_test, y_pred), 4))
print("♦ RMSE:", round(np.sqrt(mean_squared_error(y_test, y_pred)), 4))

# ✅ Save model
joblib.dump(model, "charging_load_model.pkl")
print("♦ Model saved as charging_load_model.pkl")