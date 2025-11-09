from flask import Flask, request, jsonify, render_template
import joblib
import numpy as np
import pandas as pd

# Load trained models
svm_classifier = joblib.load("Mineral_Deposit/svm_model.pkl")  # Classification Model
model_size = joblib.load("Mineral_Deposit/rf_model_size.pkl")  # Regression Model for Deposit Size
model_grade = joblib.load("Mineral_Deposit/rf_model_grade.pkl")  # Regression Model for Deposit Grade

app = Flask(__name__)

# List of features used for regression models
regression_features = [
    "latitude", "longitude", "depth", "mineral_composition",
    "historical_deposit_size", "cluster", "distance_from_center",
    "location_cluster", "mineral_composition_scaled", "mineral_comp_poly1",
    "mineral_comp_poly2", "deposit_size_ratio", "rock_type_1", "rock_type_2",
    "rock_type_3", "depth_category_1"
]

@app.route("/")
def home():
    """Render the input form."""
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    """Classify deposit existence, then predict size and grade if applicable."""
    try:
        # Get user input safely
        data = request.form

        # Extract classification features
        depth = float(data.get("depth", 0))
        mineral_composition = float(data.get("mineral_composition", 0))
        historical_deposit_size = float(data.get("historical_deposit_size", 0))
        distance_from_center = float(data.get("distance_from_center", 0))

        # Features for classification
        features_classification = np.array([[depth, mineral_composition, historical_deposit_size, distance_from_center]])

        # Predict if a deposit exists (classification)
        deposit_exists = svm_classifier.predict(features_classification)[0]

        response = {
            "deposit_found": bool(deposit_exists),
            "message": "Mineral deposit found!" if deposit_exists else "No mineral deposit found at this location."
        }

        # If deposit exists, predict deposit size & grade (regression)
        if deposit_exists:
            # Extract all necessary regression features from user input
            regression_data = {
                "latitude": float(data.get("latitude", 0)),
                "longitude": float(data.get("longitude", 0)),
                "depth": depth,
                "mineral_composition": mineral_composition,
                "historical_deposit_size": historical_deposit_size,
                "cluster": int(data.get("cluster", 0)),
                "distance_from_center": distance_from_center,
                "location_cluster": int(data.get("location_cluster", 0)),
                "mineral_composition_scaled": float(data.get("mineral_composition_scaled", 0)),
                "mineral_comp_poly1": float(data.get("mineral_comp_poly1", 0)),
                "mineral_comp_poly2": float(data.get("mineral_comp_poly2", 0)),
                "deposit_size_ratio": float(data.get("deposit_size_ratio", 0)),
                "rock_type_1": int(data.get("rock_type_1", 0)),
                "rock_type_2": int(data.get("rock_type_2", 0)),
                "rock_type_3": int(data.get("rock_type_3", 0)),
                "depth_category_1": int(data.get("depth_category_1", 0)),
            }

            # Convert the dictionary to a DataFrame
            X_reg = pd.DataFrame([regression_data])

            # Predict deposit size & grade
            deposit_size = model_size.predict(X_reg)[0]
            deposit_grade = model_grade.predict(X_reg)[0]

            response.update({
                "deposit_size": round(deposit_size, 2),
                "deposit_grade": round(deposit_grade, 2),
                "message": "Mineral deposit found! Predicted size and grade provided."
            })

        return jsonify(response)

    except Exception as e:
        print(f"Error: {str(e)}")  # Logs error to console for debugging
        return jsonify({"error": "An error occurred while processing your request."})

if __name__ == "__main__":
    app.run(debug=True)
