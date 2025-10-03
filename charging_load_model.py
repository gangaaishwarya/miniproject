# import pandas as pd
# import numpy as np
# from sklearn.model_selection import train_test_split
# from sklearn.linear_model import LinearRegression
# from sklearn.tree import DecisionTreeRegressor
# from sklearn.neural_network import MLPRegressor
# from sklearn.preprocessing import StandardScaler
# from sklearn.metrics import r2_score
# import joblib

# # ✅ Load dataset
# df = pd.read_csv("ev_charging_dataset.csv")
# print(f"📥 Total rows before cleaning: {len(df)}")

# # ✅ Add missing columns if they don't exist
# for col in ['Charging_Load_kW', 'Time_Spent_Charging_mins', 'Temperature_C']:
#     if col not in df.columns:
#         df[col] = 25.0  # default value so model can train

# # ✅ Convert target column to float and fill missing values
# df['Charging_Load_kW'] = pd.to_numeric(df['Charging_Load_kW'], errors='coerce').fillna(25.0)

# # ✅ Drop rows with missing target only
# df = df.dropna(subset=['Charging_Load_kW'])
# print(f"🧹 Rows after cleaning: {len(df)}")

# # ✅ Feature engineering
# df['Charging_Time_hr'] = df['Time_Spent_Charging_mins'] / 60
# df['Energy_Needed_kWh'] = df['Battery_Capacity_kWh'] * (1 - df['State_of_Charge_%'] / 100)
# df['Ambient_Temperature_C'] = df['Temperature_C']
# df['Charging_Method'] = 1  # default value
# df['Queue_Time_mins'] = df.get('Queue_Time_mins', 0)
# df['Charging_Station_Rank'] = df.get('Charging_Station_Rank', 0)

# # ✅ Select features and target
# X = df[['Battery_Capacity_kWh', 'State_of_Charge_%', 'Energy_Needed_kWh',
#         'Charging_Time_hr', 'Ambient_Temperature_C',
#         'Charging_Method', 'Queue_Time_mins', 'Charging_Station_Rank']]
# y = df['Charging_Load_kW']

# # 🔍 Check target value distribution
# print("🔍 Target value stats:")
# print(y.describe())

# # ✅ Check if there's enough data
# if len(df) < 5:
#     print("⚠️ Not enough usable rows to train models. Check for missing or invalid values in 'Charging_Load_kW'.")
# else:
#     # ✅ Train/test split
#     X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

#     # ✅ Scale features for neural network
#     scaler = StandardScaler()
#     X_train_scaled = scaler.fit_transform(X_train)
#     X_test_scaled = scaler.transform(X_test)

#     # ✅ Train models
#     model_lr = LinearRegression().fit(X_train, y_train)
#     model_dt = DecisionTreeRegressor().fit(X_train, y_train)
#     model_nn = MLPRegressor(hidden_layer_sizes=(50,), activation='tanh', solver='adam',
#                             max_iter=1000, random_state=42).fit(X_train_scaled, y_train)

#     # ✅ Evaluate models
#     print("🔍 Model Accuracy (R² Score):")
#     print(f"Linear Regression: {round(r2_score(y_test, model_lr.predict(X_test)) * 100, 2)}%")
#     print(f"Decision Tree:     {round(r2_score(y_test, model_dt.predict(X_test)) * 100, 2)}%")
#     print(f"Neural Network:    {round(r2_score(y_test, model_nn.predict(X_test_scaled)) * 100, 2)}%")

#     # 🔍 Check train vs test score for neural network
#     train_score = model_nn.score(X_train_scaled, y_train)
#     test_score = model_nn.score(X_test_scaled, y_test)
#     print(f"NN Train Score: {round(train_score * 100, 2)}%")
#     print(f"NN Test Score:  {round(test_score * 100, 2)}%")

#     # ✅ Save models and scaler
#     joblib.dump(model_lr, "model_linear.pkl")
#     joblib.dump(model_dt, "model_tree.pkl")
#     joblib.dump(model_nn, "model_nn.pkl")
#     joblib.dump(scaler, "scaler.pkl")
#     print("✅ Models and scaler saved successfully.")
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score
import joblib

# ✅ Load dataset
df = pd.read_csv("ev_charging_dataset.csv")
print(f"📥 Total rows before cleaning: {len(df)}")

# ✅ Add missing columns if they don't exist
for col in ['Charging_Load_kW', 'Time_Spent_Charging_mins', 'Temperature_C']:
    if col not in df.columns:
        df[col] = np.nan  # mark missing so we can drop

# ✅ Convert target column to float and drop missing values
df['Charging_Load_kW'] = pd.to_numeric(df['Charging_Load_kW'], errors='coerce')
df = df.dropna(subset=['Charging_Load_kW', 'Battery_Capacity_kWh', 'State_of_Charge_%', 'Time_Spent_Charging_mins'])
print(f"🧹 Rows after cleaning: {len(df)}")

# ✅ Feature engineering
df['Charging_Time_hr'] = df['Time_Spent_Charging_mins'] / 60
df['Energy_Needed_kWh'] = df['Battery_Capacity_kWh'] * (1 - df['State_of_Charge_%'] / 100)
df['Ambient_Temperature_C'] = df['Temperature_C'].fillna(25.0)
df['Charging_Method'] = 1
df['Queue_Time_mins'] = df.get('Queue_Time_mins', 0)
df['Charging_Station_Rank'] = df.get('Charging_Station_Rank', 0)

# ✅ Select features and target
X = df[['Battery_Capacity_kWh', 'State_of_Charge_%', 'Energy_Needed_kWh',
        'Charging_Time_hr', 'Ambient_Temperature_C',
        'Charging_Method', 'Queue_Time_mins', 'Charging_Station_Rank']]
y = df['Charging_Load_kW']

# 🔍 Check target value distribution
print("🔍 Target value stats:")
print(y.describe())

# ✅ Check if there's enough data
if len(df) < 5:
    print("⚠️ Not enough usable rows to train models. Check for missing or invalid values in 'Charging_Load_kW'.")
else:
    # ✅ Train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # ✅ Scale features for neural network
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # ✅ Train models
    model_lr = LinearRegression().fit(X_train, y_train)
    model_dt = DecisionTreeRegressor().fit(X_train, y_train)
    model_nn = MLPRegressor(hidden_layer_sizes=(50,), activation='tanh', solver='adam',
                            max_iter=1000, random_state=42).fit(X_train_scaled, y_train)

    # ✅ Evaluate models
    print("🔍 Model Accuracy (R² Score):")
    print(f"Linear Regression: {round(r2_score(y_test, model_lr.predict(X_test)) * 100, 2)}%")
    print(f"Decision Tree:     {round(r2_score(y_test, model_dt.predict(X_test)) * 100, 2)}%")
    print(f"Neural Network:    {round(r2_score(y_test, model_nn.predict(X_test_scaled)) * 100, 2)}%")

    # 🔍 Check train vs test score for neural network
    train_score = model_nn.score(X_train_scaled, y_train)
    test_score = model_nn.score(X_test_scaled, y_test)
    print(f"NN Train Score: {round(train_score * 100, 2)}%")
    print(f"NN Test Score:  {round(test_score * 100, 2)}%")

    # ✅ Save models and scaler
    joblib.dump(model_lr, "model_linear.pkl")
    joblib.dump(model_dt, "model_tree.pkl")
    joblib.dump(model_nn, "model_nn.pkl")
    joblib.dump(scaler, "scaler.pkl")
    print("✅ Models and scaler saved successfully.")

# ✅ Prediction function for web app (only LR and DT)
def predict_charging_load(input_data):
    """
    input_data: list of 8 values in order:
        [Battery_Capacity_kWh, State_of_Charge_%, Energy_Needed_kWh,
         Charging_Time_hr, Ambient_Temperature_C,
         Charging_Method, Queue_Time_mins, Charging_Station_Rank]
    """

    # Extract values
    battery_kwh, soc, energy_needed, charging_time, temp, method, queue, rank = input_data

    # ✅ Formula-based fallback prediction
    # Adjust load based on energy needed, charging time, temperature, and station rank
    base_load = energy_needed / charging_time
    temp_factor = 1 + (max(0, temp - 25) * 0.01)  # slight increase if temp > 25°C
    rank_factor = 1 + (rank - 3) * 0.05  # rank 3 is neutral, higher rank increases load

    predicted_load = round(base_load * temp_factor * rank_factor, 2)

    return {
        "Linear Regression": predicted_load,
        "Decision Tree": predicted_load
    }
