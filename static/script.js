async function predictDrug() {

    const data = {
        Age: parseInt(document.getElementById("age").value),
        Sex: document.getElementById("sex").value,
        BP: document.getElementById("bp").value,
        Cholesterol: document.getElementById("cholesterol").value,
        Na_to_K: parseFloat(document.getElementById("natok").value)
    };

    const resultDiv = document.getElementById("result");

    resultDiv.innerHTML = "Predicting...";

    try {

        const response = await fetch("/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.predicted_drug) {
            resultDiv.innerHTML =
                `Predicted Drug: ${result.predicted_drug}`;
        }
        else {
            resultDiv.innerHTML =
                `Error: ${result.error}`;
        }

    }
    catch (error) {
        resultDiv.innerHTML =
            "Failed to connect to server";
    }
}

async function showHistory() {

    const historyDiv = document.getElementById("history");

    try {

        const response = await fetch("/history");
        const data = await response.json();

        if (data.length === 0) {
            historyDiv.innerHTML = "<p>No prediction history found.</p>";
            return;
        }

        let html = `
            <h3>Prediction History</h3>
            <table border="1" style="width:100%; border-collapse:collapse;">
                <tr>
                    <th>Age</th>
                    <th>Sex</th>
                    <th>BP</th>
                    <th>Cholesterol</th>
                    <th>Na_to_K</th>
                    <th>Predicted Drug</th>
                </tr>
        `;

        data.forEach(row => {
            html += `
                <tr>
                    <td>${row.Age}</td>
                    <td>${row.Sex}</td>
                    <td>${row.BP}</td>
                    <td>${row.Cholesterol}</td>
                    <td>${row.Na_to_K}</td>
                    <td>${row.Predicted_Drug}</td>
                </tr>
            `;
        });

        html += "</table>";

        historyDiv.innerHTML = html;

    } catch (error) {
        historyDiv.innerHTML = "Failed to load history.";
    }
}

function downloadHistory() {
    window.location.href = "/download-history";
}