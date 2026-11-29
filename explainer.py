import re

# Each rule: (name, pattern to find, explanation)
RULES = [
    ("Urgent language",
     r"\b(?:urgent|urgently|immediately|act now|final notice|limited time)\b",
     "Pressure to act fast can stop you from checking."),
    ("Account threat",
     r"\b(?:account|card|sim)\b.{0,40}?\b(?:blocked|suspended|closed|deactivated)\b",
     "Scammers may threaten you with losing access."),
    ("Link or link request",
     r"(?:https?://|www\.)\S+|\b(?:this|the) link\b|\bclick here\b",
     "A link may lead to a fake website."),
    ("Sensitive detail or verification",
     r"\b(?:otp|pin|password|cvv|kyc)\b",
     "Be careful with requests involving private details."),
    ("Prize or reward",
     r"\b(?:prize|winner|won|lottery|reward|cashback)\b",
     "Unexpected rewards are a common bait."),
]


def find_warning_signs(message):
    found = []

    for name, pattern, reason in RULES:
        matches = [m.group() for m in re.finditer(pattern, message, re.IGNORECASE)]

        if matches:
            found.append({"name": name, "matches": matches, "reason": reason})

    return found


def explain_words(model, message):
    vectorizer = model.named_steps["tfidf"]
    classifier = model.named_steps["classifier"]

    row = vectorizer.transform([message])
    words = vectorizer.get_feature_names_out()
    weights = classifier.coef_[0]

    effects = []
    for index, value in zip(row.indices, row.data):
        effect = float(value * weights[index])
        effects.append({"word": str(words[index]), "effect": round(effect, 3)})

    effects.sort(key=lambda item: item["effect"], reverse=True)

    towards_spam = [item for item in effects if item["effect"] > 0][:5]
    towards_ham = [item for item in effects if item["effect"] < 0][-3:]

    return {"towards_spam": towards_spam, "towards_legitimate": towards_ham}