const messageBox = document.getElementById("message");
const button = document.getElementById("analyse-button");
const resultBox = document.getElementById("result");
const predictionText = document.getElementById("prediction");
const scoreText = document.getElementById("score");
const noteText = document.getElementById("note");
const details = document.getElementById("details");
const preview = document.getElementById("preview");

function showResult(title, scoreLine, note, style) {
    predictionText.textContent = title;
    scoreText.textContent = scoreLine;
    noteText.textContent = note;
    resultBox.className = "card " + style;
    resultBox.hidden = false;
}

// Fill a list on the page with lines of text
function fillList(id, lines, emptyText) {
    const list = document.getElementById(id);
    list.replaceChildren();

    const items = lines.length > 0 ? lines : [emptyText];

    for (const line of items) {
        const item = document.createElement("li");
        item.textContent = line;
        list.appendChild(item);
    }
}

// Show the message and highlight the phrases found by the rules
function highlightMessage(message, warnings) {
    preview.replaceChildren();

    const phrases = warnings.flatMap(warning => warning.matches);

    if (phrases.length === 0) {
        preview.textContent = message;
        return;
    }

    phrases.sort((a, b) => b.length - a.length);

    const safePhrases = phrases.map(
        phrase => phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")
    );
    const pattern = new RegExp(
        "(?<!\\w)(" + safePhrases.join("|") + ")(?!\\w)", "gi"
    );

    // After splitting, every second part is a matched phrase
    message.split(pattern).forEach(function (part, index) {
        if (index % 2 === 1) {
            const mark = document.createElement("mark");
            mark.textContent = part;
            preview.appendChild(mark);
        } else {
            preview.appendChild(document.createTextNode(part));
        }
    });
}

function showDetails(message, data) {
    highlightMessage(message, data.warning_signs);

    fillList(
        "warnings",
        data.warning_signs.map(w => w.name + ": " + w.reason),
        "None of our rules matched. This does not mean the message is safe."
    );

    fillList(
        "spam-words",
        data.word_influence.towards_spam.map(w => w.word + " (+" + w.effect + ")"),
        "No known words pushed the score up."
    );

    fillList(
        "ham-words",
        data.word_influence.towards_legitimate.map(w => w.word + " (" + w.effect + ")"),
        "No known words pushed the score down."
    );

    details.hidden = false;
}

button.addEventListener("click", async function () {
    const message = messageBox.value;

    resultBox.hidden = true;
    details.hidden = true;
    button.disabled = true;
    button.textContent = "Analysing...";

    try {
        const response = await fetch("/api/analyse", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();

        if (!response.ok) {
            showResult("Could not analyse", "", data.error, "");
        } else {
            const style = data.prediction === "Potentially Suspicious"
                ? "suspicious"
                : "legitimate";

            showDetails(message, data);
            showResult(
                data.prediction,
                "Model spam score: " + data.risk_score + " out of 100",
                data.note,
                style
            );
        }
    } catch (error) {
        showResult(
            "Could not analyse",
            "",
            "Check that the Flask app is running, then try again.",
            ""
        );
    } finally {
        loadDashboard();
        button.disabled = false;
        button.textContent = "Analyse";
    }
});
