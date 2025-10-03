import joblib

# Load the saved model
model = joblib.load("charging_load_model.pkl")

# Print the model type
print("✅ This model is:", type(model))

# Print model details
print("\n📋 Model contents:")
print(model)
