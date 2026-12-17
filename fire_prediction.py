import numpy as np
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


# Model file location
MODEL_PATH = Path(__file__).resolve().parent / "fire_model.pkl"


# Generate simulated forest sensor dataset
def generate_dataset(samples=2000):

    np.random.seed(42)

    temperature = np.random.uniform(15, 50, samples)

    humidity = np.random.uniform(10, 100, samples)

    smoke = np.random.uniform(0, 1000, samples)

    leaf_density = np.random.uniform(0, 100, samples)

    fire_risk = []

    for i in range(samples):

        risk = (
            temperature[i] > 35
            and humidity[i] < 35
            and smoke[i] > 300
        )

        fire_risk.append(1 if risk else 0)

    data = pd.DataFrame({

        "Temperature": temperature,

        "Humidity": humidity,

        "Smoke": smoke,

        "Leaf_Density": leaf_density,

        "Fire": fire_risk

    })

    return data


# Train Random Forest Machine Learning model
def train_model():

    data = generate_dataset()

    X = data[
        [
            "Temperature",
            "Humidity",
            "Smoke",
            "Leaf_Density"
        ]
    ]

    y = data["Fire"]

    X_train, X_test, y_train, y_test = train_test_split(

        X,
        y,
        test_size=0.2,
        random_state=42

    )

    model = RandomForestClassifier(

        n_estimators=100,

        random_state=42

    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    # Save trained model
    joblib.dump(model, MODEL_PATH)

    return model, accuracy


# Load existing trained model
def load_model():

    if MODEL_PATH.exists():

        return joblib.load(MODEL_PATH)

    # Train model if model file is missing
    model, _ = train_model()

    return model


# Predict forest fire risk
def predict_fire_risk(
    temperature,
    humidity,
    smoke,
    leaf_density
):

    model = load_model()

    # Multi-sensor input
    input_data = pd.DataFrame(

        [[
            temperature,
            humidity,
            smoke,
            leaf_density
        ]],

        columns=[
            "Temperature",
            "Humidity",
            "Smoke",
            "Leaf_Density"
        ]

    )

    # Random Forest prediction
    prediction = model.predict(input_data)[0]

    # Estimated fire probability
    probability = float(
        model.predict_proba(input_data)[0][1] * 100
    )

    # Fire risk classification
    if probability < 25:

        status = "LOW"

    elif probability < 50:

        status = "MODERATE"

    elif probability < 75:

        status = "HIGH"

    else:

        status = "CRITICAL"

    return status, probability, prediction