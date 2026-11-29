from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

# 1. Load the clean data
data = pd.read_csv("data/sms_clean.csv", keep_default_na=False)

messages = data["message"]
labels = data["label"]

# 2. Split into training and testing sets
train_messages, test_messages, train_labels, test_labels = train_test_split(
    messages,
    labels,
    test_size=0.2,
    random_state=42,
    stratify=labels,
)

print("Training messages:", len(train_messages))
print("Testing messages:", len(test_messages))

# 3. Build the model
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LogisticRegression(class_weight="balanced", max_iter=1000)),
])

# 4. Train it
model.fit(train_messages, train_labels)

# 5. Test it on the hidden messages
predictions = model.predict(test_messages)

print("\nClassification report:")
print(classification_report(test_labels, predictions, digits=3))

print("Confusion matrix (order: ham, spam):")
print(confusion_matrix(test_labels, predictions, labels=["ham", "spam"]))

# 6. Save the trained model
Path("model").mkdir(exist_ok=True)
joblib.dump(model, "model/scam_model.joblib")

print("\nSaved: model/scam_model.joblib")