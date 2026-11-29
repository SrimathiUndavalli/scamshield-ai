function setBar(id, count, total) {
    const percent = total > 0 ? (count / total) * 100 : 0;
    document.getElementById(id).style.width = percent + "%";
}

function showHistory(scans) {
    const body = document.getElementById("history-body");
    body.replaceChildren();

    for (const scan of scans) {
        const row = document.createElement("tr");
        const values = [scan.created_at, scan.message, scan.prediction, scan.risk_score];

        for (const value of values) {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        }
        body.appendChild(row);
    }
}

async function loadDashboard() {
    const status = document.getElementById("dashboard-status");

    try {
        const response = await fetch("/api/history");
        if (!response.ok) {
            throw new Error("History request failed");
        }
        const data = await response.json();

        document.getElementById("total-count").textContent = data.total;
        document.getElementById("suspicious-count").textContent = data.suspicious;
        document.getElementById("legitimate-count").textContent = data.legitimate;

        setBar("suspicious-bar", data.suspicious, data.total);
        setBar("legitimate-bar", data.legitimate, data.total);
        showHistory(data.recent);

        status.textContent = data.total === 0 ? "No scans yet." : "";
    } catch (error) {
        status.textContent = "Could not load the history.";
    }
}

loadDashboard();