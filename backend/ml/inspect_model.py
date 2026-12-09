
import joblib
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parent / "solar_power_model.pkl"

print("Loading existing model...")

model = joblib.load(MODEL_PATH)

print("\nModel type:")
print(type(model))

print("\nModel details:")
print(model)

if hasattr(model, "n_features_in_"):
    print("\nNumber of input features:")
    print(model.n_features_in_)

if hasattr(model, "feature_names_in_"):
    print("\nTraining feature names:")
    print(model.feature_names_in_)

if hasattr(model, "n_estimators"):
    print("\nNumber of estimators:")
    print(model.n_estimators)

if hasattr(model, "feature_importances_"):
    print("\nFeature importances:")
    print(model.feature_importances_)

print("\nInspection completed.")
