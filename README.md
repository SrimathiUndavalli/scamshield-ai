# ScamShield AI

An explainable SMS spam detection web app with a rule-based URL checker.

It flags messages that look like spam. It cannot confirm that a message is a scam, or that it is safe.

## Live demo

https://scamshield-ai-3bhm.onrender.com/

It runs on Render's free plan and sleeps when unused, so the first load can take 50 seconds or more. Use made-up examples only. This is a demo, not a safety guarantee.

## Screenshots

### Message analysis and explanation

![Message analysis result with explanation](screenshots/1-result.png)

### Dashboard

![Dashboard with scan counts and history](screenshots/2-dashboard.png)

### URL checker

![URL checker showing three warning signs](screenshots/3-url-checker.png)

## Features

- Classifies a message as "Potentially Suspicious" or "Predicted Legitimate"
- Shows the model's spam score out of 100 (not a proven probability)
- Shows which words pushed the score up or down
- Highlights phrases matched by fixed warning-sign rules
- Shows safety advice
- Checks the text of a URL using fixed rules, without visiting it
- Saves scan history in SQLite and shows a simple dashboard
- Hides email addresses and many long numbers before saving

## Tech stack

Python, Pandas, Scikit-learn, Flask, SQLite, HTML, CSS, JavaScript

## How it works

1. JavaScript sends the message to the Flask backend as JSON.
2. TF-IDF turns the text into numbers.
3. Logistic Regression predicts spam or ham (legitimate).
4. Word influence is each word's TF-IDF value multiplied by its learned weight.
5. Separate fixed rules look for warning signs. They do not change the model score.
6. The scan is saved in SQLite and the result is shown on the page.

## Dataset

[SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection), UCI Machine Learning Repository.

Citation: Almeida, T. & Hidalgo, J. (2011). SMS Spam Collection [Dataset]. https://doi.org/10.24432/C5CC84

It has 5,574 messages. After removing 403 exact repeats, 5,171 remain: 4,518 ham and 653 spam.

## Model results

Stratified 80/20 split: 4,136 training messages and 1,035 test messages.

| Measure | Result |
|---|---|
| Accuracy | 97.6% |
| Spam precision | 89.6% |
| Spam recall | 91.6% |
| Spam F1-score | 90.6% |

Predicting "ham" for every test message would give 87.3% accuracy and catch no spam.

| | Predicted ham | Predicted spam |
|---|---|---|
| Actual ham | 890 | 14 |
| Actual spam | 11 | 120 |

## Run it on Windows

This project was built with Python 3.11.9. Git is needed to download it with the command below.

1. Download the code and open its folder in PowerShell:

```powershell
git clone https://github.com/SrimathiUndavalli/scamshield-ai.git
cd scamshield-ai
```

2. Create a virtual environment and install the packages:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Download the dataset ZIP from the UCI link above. Extract it into a folder named `data` inside the project, so that the file `data/SMSSpamCollection` exists.

4. Clean the data, train the model and start the app:

```powershell
.\venv\Scripts\python.exe clean_data.py
.\venv\Scripts\python.exe train_model.py
.\venv\Scripts\python.exe app.py
```

5. Open http://127.0.0.1:5000 in your browser. Press Ctrl + C in PowerShell to stop the app.

## Online demo mode

Setting the environment variable `PUBLIC_DEMO` to `1` turns off saving scans and the history address, and hides the dashboard.

In both modes, the app accepts up to 30 POST checks per minute, shared by all users of one running app process. This is a basic limit, not full protection against abuse. It resets when the app restarts.

`get_data.py` downloads the dataset from UCI, for use when setting up a server. `gunicorn` is listed in the requirements to run the app on a Linux host.

## API

| Method | Address | Purpose |
|---|---|---|
| POST | `/api/analyse` | Analyse a message |
| POST | `/api/check-url` | Check the text of a URL |
| GET | `/api/history` | Get counts and the 10 newest scans |

## Limitations

- The model learned from an old, English SMS dataset. It labels spam, not necessarily scams.
- The message model is not designed to judge web addresses. For example, it labelled a test address "Predicted Legitimate" although the URL checker found three warning signs.
- It has not been evaluated on current scams, WhatsApp messages, emails or Hinglish.
- It can raise false alarms and miss spam.
- Word influence shows learned patterns, not understanding or proof.
- The URL checker does not visit sites or check lists of known bad links.
- Hiding private details is incomplete. Names, passwords and details in links may be saved.
- There are no user accounts. In local mode, anyone who can reach the app can see the scan history. Never expose local debug mode publicly. An online demo must use `PUBLIC_DEMO=1` and a production server such as Gunicorn. In the online demo, submitted text is still sent to the hosting server.

## Possible improvements

- Evaluate on newer and more varied scam messages
- Add automated tests
- Add user accounts and private history before offering history online