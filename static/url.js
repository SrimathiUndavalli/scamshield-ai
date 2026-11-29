const urlButton = document.getElementById("url-button");

urlButton.addEventListener("click", async function () {
    const box = document.getElementById("url-result");
    const title = document.getElementById("url-title");
    const list = document.getElementById("url-signs");

    box.hidden = true;
    list.replaceChildren();
    urlButton.disabled = true;

    try {
        const response = await fetch("/api/check-url", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: document.getElementById("url-input").value })
        });
        const data = await response.json();

        if (!response.ok) {
            title.textContent = data.error;
        } else {
            title.textContent = data.signs.length > 0
                ? "Warning signs found for " + data.host + ": " + data.signs.length
                : "No warning signs matched for " + data.host;

            for (const sign of data.signs) {
                const item = document.createElement("li");
                item.textContent = sign;
                list.appendChild(item);
            }
        }
    } catch (error) {
        title.textContent = "Could not check. Is the Flask app running?";
    } finally {
        box.hidden = false;
        urlButton.disabled = false;
    }
});