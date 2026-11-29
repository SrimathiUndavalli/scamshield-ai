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

print("Rows and columns:", data.shape)

print("\nFirst 5 messages:")
print(data.head())

print("\nMessages in each group:")
print(data["label"].value_counts())

print("\nMissing values:")
print(data.isna().sum())

blank_count = (data["message"].str.strip() == "").sum()
print("\nBlank messages:", blank_count)

duplicate_count = data.duplicated(subset=["message"]).sum()
print("Repeated messages:", duplicate_count)

label_counts = data.groupby("message")["label"].nunique()
print("Messages with both labels:", (label_counts > 1).sum())