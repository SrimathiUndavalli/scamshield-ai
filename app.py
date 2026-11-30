import threading
import time
from collections import deque
import os
from pathlib import Path

import joblib
from flask import Flask, jsonify, render_template, request

from database import create_table, get_history, save_scan
from explainer import explain_words, find_warning_signs
from url_checker import check_url

app = Flask(__name__)

# Online demo mode turns off saving and history
PUBLIC_DEMO = os.environ.get("PUBLIC_DEMO") == "1"

# Load the trained model once, when the app starts
MODEL_PATH = Path(__file__).parent / "model" / "scam_model.joblib"
model = joblib.load(MODEL_PATH)

if not PUBLIC_DEMO:
    create_table()


# Basic speed limit, shared by all visitors
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # largest request: 64 KB
MAX_CHECKS_PER_MINUTE = 30
recent_checks = deque()
limit_lock = threading.Lock()


@app.before_request
def limit_requests():
    if request.method != "POST":
        return None

    with limit_lock:
        now = time.monotonic()

        # Forget checks older than 60 seconds
        while recent_checks and now - recent_checks[0] > 60:
            recent_checks.popleft()

        if len(recent_checks) >= MAX_CHECKS_PER_MINUTE:
            return jsonify({"error": "Too many checks. Wait a minute and try again."}), 429

        recent_checks.append(now)

    return None
@app.route("/")
def home():
    return render_template("index.html", public_demo=PUBLIC_DEMO)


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

    if not PUBLIC_DEMO:
        save_scan(message, result, round(float(spam_score) * 100, 1))

    return jsonify({
        "prediction": result,
        "risk_score": round(float(spam_score) * 100, 1),
        "note": "This is a model estimate, not a guarantee of safety.",
        "word_influence": explain_words(model, message),
        "warning_signs": find_warning_signs(message),
    })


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


@app.route("/api/history")
def history():
    if PUBLIC_DEMO:
        return jsonify({"error": "History is turned off."}), 404

    return jsonify(get_history())


if __name__ == "__main__":
    app.run(debug=True)