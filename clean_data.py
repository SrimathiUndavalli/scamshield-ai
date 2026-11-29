import csv
import pandas as pd

data = pd.read_csv(
    "data/SMSSpamCollection",
    sep="\t",
    header=None,
    names=["label", "message"],
    quoting=csv.QUOTE_NONE,
    encoding="utf-8",
)

print("Rows before cleaning:", len(data))

clean_data = data.drop_duplicates(subset=["message"])

print("Rows after cleaning:", len(clean_data))

print("\nMessages in each group:")
print(clean_data["label"].value_counts())

clean_data.to_csv("data/sms_clean.csv", index=False, encoding="utf-8")

print("\nSaved: data/sms_clean.csv")