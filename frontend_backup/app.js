
const fileInput = document.getElementById("fileInput");
const uploadButton = document.getElementById("uploadButton");
const fileName = document.getElementById("fileName");
const message = document.getElementById("message");
const results = document.getElementById("results");

let selectedFile = null;

fileInput.addEventListener("change", () => {
    selectedFile = fileInput.files[0] || null;

    fileName.textContent = selectedFile
        ? selectedFile.name
        : "No file selected";

    message.textContent = "";
});

uploadButton.addEventListener("click", async () => {
    if (!selectedFile) {
        message.textContent = "Please select a CSV file first.";
        message.style.color = "#ff8888";
        return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    uploadButton.disabled = true;
    uploadButton.textContent = "Analysing...";
    message.textContent = "Uploading and processing your light curve...";
    message.style.color = "#c1b5ff";

    try {
        const response = await fetch("/upload-lightcurve", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        displayResults(data);

        message.textContent = "Analysis completed successfully.";
        message.style.color = "#70e3b1";

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "#ff8888";

    } finally {
        uploadButton.disabled = false;
        uploadButton.textContent = "Analyse Light Curve";
    }
});


function displayResults(data) {
    results.classList.remove("hidden");

    document.getElementById("resultFilename").textContent =
        data.filename;

    document.getElementById("totalRows").textContent =
        data.total_rows.toLocaleString();

    document.getElementById("validRows").textContent =
        data.valid_rows.toLocaleString();

    document.getElementById("removedRows").textContent =
        data.removed_rows.toLocaleString();

    document.getElementById("timeSpan").textContent =
        data.time_span.toFixed(2) + " days";

    document.getElementById("meanFlux").textContent =
        data.mean_flux.toFixed(6);

    document.getElementById("stdFlux").textContent =
        data.std_flux.toFixed(6);

    const validPercentage =
        (data.valid_rows / data.total_rows) * 100;

    document.getElementById("validPercentage").textContent =
        validPercentage.toFixed(2) + "%";

    document.getElementById("qualityBar").style.width =
        validPercentage + "%";

    document.getElementById("qualityDescription").textContent =
        `${data.valid_rows.toLocaleString()} valid observations out of ` +
        `${data.total_rows.toLocaleString()} original rows.`;

    drawLightCurve(data.preview_points);

    results.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


function drawLightCurve(points) {
    const canvas = document.getElementById("lightCurveChart");
    const ctx = canvas.getContext("2d");

    const width = canvas.clientWidth;
    const height = 300;
    const pixelRatio = window.devicePixelRatio || 1;

    canvas.width = width * pixelRatio;
    canvas.height = height * pixelRatio;

    ctx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    ctx.clearRect(0, 0, width, height);

    if (!points || points.length < 2) {
        ctx.fillStyle = "#a8b2c9";
        ctx.fillText("Not enough points to display.", 20, 30);
        return;
    }

    const margin = {
        left: 65,
        right: 20,
        top: 20,
        bottom: 40
    };

    const plotWidth = width - margin.left - margin.right;
    const plotHeight = height - margin.top - margin.bottom;

    const times = points.map(point => point.time);
    const fluxes = points.map(point => point.flux);

    const minTime = Math.min(...times);
    const maxTime = Math.max(...times);

    const minFlux = Math.min(...fluxes);
    const maxFlux = Math.max(...fluxes);

    const fluxRange = maxFlux - minFlux || 1;

    // Draw horizontal grid lines and flux labels.
    ctx.font = "11px Arial";
    ctx.textAlign = "right";

    for (let i = 0; i <= 4; i++) {
        const y = margin.top + (plotHeight / 4) * i;
        const value = maxFlux - (fluxRange / 4) * i;

        ctx.strokeStyle = "#293653";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(margin.left, y);
        ctx.lineTo(width - margin.right, y);
        ctx.stroke();

        ctx.fillStyle = "#a8b2c9";
        ctx.fillText(value.toFixed(5), margin.left - 8, y + 4);
    }

    // Draw the light curve.
    ctx.beginPath();
    ctx.strokeStyle = "#a494ff";
    ctx.lineWidth = 1.4;

    points.forEach((point, index) => {
        const x = margin.left +
            ((point.time - minTime) / (maxTime - minTime || 1)) *
            plotWidth;

        const y = margin.top +
            ((maxFlux - point.flux) / fluxRange) *
            plotHeight;

        if (index === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    });

    ctx.stroke();

    // Draw axes.
    ctx.strokeStyle = "#8491ad";
    ctx.beginPath();
    ctx.moveTo(margin.left, margin.top);
    ctx.lineTo(margin.left, height - margin.bottom);
    ctx.lineTo(width - margin.right, height - margin.bottom);
    ctx.stroke();

    ctx.fillStyle = "#a8b2c9";
    ctx.textAlign = "center";
    ctx.fillText("Time (days)", margin.left + plotWidth / 2, height - 8);

    ctx.save();
    ctx.translate(15, margin.top + plotHeight / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("Normalized Flux", 0, 0);
    ctx.restore();
}
