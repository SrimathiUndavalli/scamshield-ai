from pathlib import Path

import joblib
from flask import Flask, jsonify, render_template, request
from explainer import explain_words, find_warning_signs
from url_checker import check_url
from database import create_table, get_history, save_scan
app = Flask(__name__)

# Load the trained model once, when the app starts
MODEL_PATH = Path(__file__).parent / "model" / "scam_model.joblib"
model = joblib.load(MODEL_PATH)
create_table()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/analyse", methods=["POST"])
def analyse():
    data = request.get_json(silent=True)

    # Check that the input is usable
    if not isinstance(data, dict) or not isinstance(data.get("message"), str):
        return jsonify({"error": "Please send a text message."}), 400

    message = data["message"].strip()

    if not message:
        return jsonify({"error": "The message is empty."}), 400

    if len(message) > 5000:
        return jsonify({"error": "Use 5000 characters or fewer."}), 400

    # Ask the model
    prediction = model.predict([message])[0]
    spam_position = list(model.classes_).index("spam")
    spam_score = model.predict_proba([message])[0][spam_position]

    if prediction == "spam":
        result = "Potentially Suspicious"
    else:
        result = "Predicted Legitimate"

    save_scan(message, result, round(float(spam_score) * 100, 1))
    return jsonify({
        "prediction": result,
        "risk_score": round(float(spam_score) * 100, 1),
        "note": "This is a model estimate, not a guarantee of safety.",
                "word_influence": explain_words(model, message),
        "warning_signs": find_warning_signs(message),
    })

@app.route("/api/history")
def history():
    return jsonify(get_history())
@app.route("/api/check-url", methods=["POST"])
def check_url_route():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get("url"), str):
        return jsonify({"error": "Please send a web address."}), 400

    url = data["url"].strip()

    if not url or len(url) > 2000:
        return jsonify({"error": "Enter an address up to 2000 characters."}), 400

    report = check_url(url)

    if report is None:
        return jsonify({"error": "Enter a valid web address."}), 400

    return jsonify(report)
if __name__ == "__main__":
    app.run(debug=True)