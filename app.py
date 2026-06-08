from flask import Flask, request, jsonify, render_template, send_file
import pandas as pd
import joblib
import os

app = Flask(__name__)

# History CSV file
HISTORY_FILE = "prediction_history.csv"

# Load saved files
model = joblib.load("drug_model.pkl")
preprocessing = joblib.load("preprocessing.pkl")
feature_columns = joblib.load("features.pkl")


def preprocess_input(data):
    df = pd.DataFrame([data])

    # Age Binning
    df["Age_binned"] = pd.cut(
        df["Age"],
        bins=preprocessing["age_bins"],
        labels=preprocessing["age_labels"],
        include_lowest=True
    )

    # Na_to_K Binning
    df["Na_to_K_binned"] = pd.cut(
        df["Na_to_K"],
        bins=preprocessing["natok_bins"],
        labels=preprocessing["natok_labels"],
        include_lowest=True
    )

    # Remove original numeric columns
    df.drop(["Age", "Na_to_K"], axis=1, inplace=True)

    # One-hot encoding
    df = pd.get_dummies(
        df,
        columns=[
            "Sex",
            "BP",
            "Cholesterol",
            "Age_binned",
            "Na_to_K_binned"
        ]
    )

    # Match training features
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0

    df = df[feature_columns]

    return df


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json()

        processed_data = preprocess_input(data)

        prediction = model.predict(processed_data)[0]

        # Save prediction history
        history_row = pd.DataFrame([{
            "Age": data["Age"],
            "Sex": data["Sex"],
            "BP": data["BP"],
            "Cholesterol": data["Cholesterol"],
            "Na_to_K": data["Na_to_K"],
            "Predicted_Drug": str(prediction)
        }])

        if os.path.exists(HISTORY_FILE):
            history_row.to_csv(
                HISTORY_FILE,
                mode="a",
                header=False,
                index=False
            )
        else:
            history_row.to_csv(
                HISTORY_FILE,
                index=False
            )

        return jsonify({
            "predicted_drug": str(prediction)
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 400


@app.route("/history")
def history():

    if not os.path.exists(HISTORY_FILE):
        return jsonify([])

    df = pd.read_csv(HISTORY_FILE)

    return jsonify(df.to_dict(orient="records"))


@app.route("/download-history")
def download_history():

    if not os.path.exists(HISTORY_FILE):
        return "No history found", 404

    return send_file(
        HISTORY_FILE,
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True)