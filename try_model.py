import joblib

model = joblib.load("model/scam_model.joblib")

message = input("Type a message: ")

prediction = model.predict([message])[0]

spam_position = list(model.classes_).index("spam")
spam_score = model.predict_proba([message])[0][spam_position]

print("Prediction:", prediction)
print("Spam score:", round(spam_score * 100, 1), "out of 100")