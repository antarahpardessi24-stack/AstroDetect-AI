(() => {

    "use strict";

    const $ = (id) => document.getElementById(id);

    const reducedMotion = window.matchMedia(

        "(prefers-reduced-motion: reduce)"

    ).matches;

    // =========================================

    // 1. HELPER FUNCTIONS

    // =========================================

    function put(id, value) {

        const element = $(id);

        if (element) element.textContent = value;

    }

    function first(object, keys, fallback = null) {

        for (const key of keys) {

            if (

                object &&

                object[key] !== undefined &&

                object[key] !== null

            ) {

                return object[key];

            }

        }

        return fallback;

    }

    function fmt(value, digits = 5) {

        if (value === null || value === undefined || value === "") {

            return "—";

        }

        const number = Number(value);

        return Number.isFinite(number)

            ? number.toLocaleString(undefined, {

                maximumFractionDigits: digits

            })

            : String(value);

    }

    async function readResponse(response) {

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {

            const detail = first(

                data,

                ["detail", "message", "error"],

                `Request failed (${response.status})`

            );

            throw new Error(

                typeof detail === "string"

                    ? detail

                    : JSON.stringify(detail)

            );

        }

        return data;

    }

    // =========================================

    // 2. CINEMATIC INTRO

    // =========================================

    function initializeIntro() {

        const intro = $("introScreen");

        const skipButton = $("skipIntro");

        const introMessage = $("introMessage");

        if (!intro) return;

        const messages = [

            "Initializing deep space observatory...",

            "Scanning stellar signals...",

            "Analyzing planetary systems...",

            "Observatory ready. Welcome explorer."

        ];

        let index = 0;

        let finished = false;

        let messageTimer;

        function closeIntro() {

            if (finished) return;

            finished = true;

            clearInterval(messageTimer);

            intro.classList.add("intro-hidden");

            setTimeout(() => intro.remove(), 1100);

        }

        if (!reducedMotion) {

            messageTimer = setInterval(() => {

                index++;

                if (index < messages.length && introMessage) {

                    introMessage.textContent = messages[index];

                }

            }, 850);

        } else if (introMessage) {

            introMessage.textContent = messages[3];

        }

        skipButton?.addEventListener("click", closeIntro);

        setTimeout(closeIntro, reducedMotion ? 300 : 3600);

    }

    initializeIntro();

    // =========================================

    // 3. COSMIC STARFIELD

    // =========================================

    const cosmicCanvas = $("cosmicCanvas");

    const ctx = cosmicCanvas?.getContext("2d");

    let stars = [];

    let shootingStars = [];

    let lastShot = 0;

    function resizeCosmos() {

        if (!cosmicCanvas || !ctx) return;

        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        cosmicCanvas.width = innerWidth * dpr;

        cosmicCanvas.height = innerHeight * dpr;

        cosmicCanvas.style.width = innerWidth + "px";

        cosmicCanvas.style.height = innerHeight + "px";

        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const count = Math.min(

            260,

            Math.floor(innerWidth * innerHeight / 5200)

        );

        stars = Array.from({ length: count }, () => ({

            x: Math.random() * innerWidth,

            y: Math.random() * innerHeight,

            radius: 0.35 + Math.random() * 1.35,

            phase: Math.random() * Math.PI * 2,

            speed: 0.5 + Math.random() * 1.8,

            drift: (Math.random() - 0.5) * 0.09,

            hue: [195, 220, 260, 280, 310][

                Math.floor(Math.random() * 5)

            ]

        }));

    }

    function drawCosmos(time) {

        if (!ctx) return;

        if (document.hidden) {

            requestAnimationFrame(drawCosmos);

            return;

        }

        ctx.clearRect(0, 0, innerWidth, innerHeight);

        for (const star of stars) {

            const brightness = reducedMotion

                ? 0.65

                : 0.28 + 0.72 * (

                    0.5 + 0.5 * Math.sin(

                        time * 0.001 * star.speed + star.phase

                    )

                );

            if (!reducedMotion) star.x += star.drift;

            if (star.x < 0) star.x = innerWidth;

            if (star.x > innerWidth) star.x = 0;

            ctx.beginPath();

            ctx.arc(

                star.x,

                star.y,

                star.radius,

                0,

                Math.PI * 2

            );

            ctx.fillStyle =

                `hsla(${star.hue},90%,88%,${brightness})`;

            ctx.shadowBlur = star.radius * 5;

            ctx.shadowColor =

                `hsla(${star.hue},100%,75%,${brightness})`;

            ctx.fill();

            if (star.radius > 1.25 && brightness > 0.85) {

                ctx.strokeStyle =

                    `rgba(220,205,255,${brightness * 0.45})`;

                ctx.lineWidth = 0.6;

                ctx.beginPath();

                ctx.moveTo(star.x - 3, star.y);

                ctx.lineTo(star.x + 3, star.y);

                ctx.moveTo(star.x, star.y - 3);

                ctx.lineTo(star.x, star.y + 3);

                ctx.stroke();

            }

        }

        ctx.shadowBlur = 0;

        if (

            !reducedMotion &&

            time - lastShot > 6500 + Math.random() * 6500

        ) {

            lastShot = time;

            shootingStars.push({

                x: Math.random() * innerWidth * 0.8,

                y: Math.random() * innerHeight * 0.45,

                vx: 7 + Math.random() * 5,

                vy: 3 + Math.random() * 2,

                life: 0,

                max: 34

            });

        }

        shootingStars = shootingStars.filter(

            star => star.life < star.max

        );

        for (const star of shootingStars) {

            star.x += star.vx;

            star.y += star.vy;

            star.life++;

            const alpha = 1 - star.life / star.max;

            const gradient = ctx.createLinearGradient(

                star.x - star.vx * 7,

                star.y - star.vy * 7,

                star.x,

                star.y

            );

            gradient.addColorStop(0, "rgba(190,145,255,0)");

            gradient.addColorStop(

                1,

                `rgba(230,220,255,${alpha})`

            );

            ctx.strokeStyle = gradient;

            ctx.lineWidth = 1.5;

            ctx.beginPath();

            ctx.moveTo(

                star.x - star.vx * 7,

                star.y - star.vy * 7

            );

            ctx.lineTo(star.x, star.y);

            ctx.stroke();

        }

        requestAnimationFrame(drawCosmos);

    }

    if (cosmicCanvas && ctx) {

        resizeCosmos();

        window.addEventListener("resize", resizeCosmos);

        requestAnimationFrame(drawCosmos);

    }

    // =========================================

    // 4. PAGE NAVIGATION

    // =========================================

    const pageButtons = document.querySelectorAll(

        ".nav-link[data-page]"

    );

    const pages = document.querySelectorAll(".page-section");

    let lastPayload = null;

    let lastBLSData = null;

    function showPage(pageId) {

        const target = $(pageId);

        if (!target) return;

        pages.forEach(page => {

            page.classList.toggle("active", page.id === pageId);

        });

        pageButtons.forEach(button => {

            button.classList.toggle(

                "active",

                button.dataset.page === pageId

            );

        });

        window.scrollTo({

            top: 0,

            behavior: reducedMotion ? "auto" : "smooth"

        });

        if (pageId === "analysisPage") {

            requestAnimationFrame(() => {

                if (lastPayload) drawLightCurve(lastPayload, false);

                if (lastBLSData) {

                    drawPhaseCurve(lastBLSData.phase_preview || [], lastBLSData);

                }

            });

        }

    }

    pageButtons.forEach(button => {

        button.addEventListener("click", () => {

            showPage(button.dataset.page);

        });

    });

    $("startExploring")?.addEventListener("click", () => {

        showPage("analysisPage");

    });

    $("brandHome")?.addEventListener("click", event => {

        event.preventDefault();

        showPage("overviewPage");

    });

    // =========================================

    // 5. CSV UPLOAD ELEMENTS

    // =========================================

    const fileInput = $("fileInput");

    const uploadButton = $("uploadButton");

    const message = $("message");

    const results = $("results");

    const analysisLoader = $("analysisLoader");

    let selectedFile = null;

    let processingTimer = null;

    let processingStage = 0;

    let activeChartAnimation = null;

    let activeCountAnimations = [];

    function setMessage(text, isError = false) {

        if (!message) return;

        message.textContent = text;

        message.classList.toggle("error", isError);

    }

    fileInput?.addEventListener("change", () => {

        selectedFile = fileInput.files?.[0] || null;

        put(

            "fileName",

            selectedFile ? selectedFile.name : "No file selected"

        );

        setMessage("");

    });

    // =========================================

    // 6. PROCESSING ANIMATION

    // =========================================

    const processingMessages = [

        "Receiving astronomical data...",

        "Validating time and flux measurements...",

        "Cleaning invalid observations...",

        "Preparing light-curve preview...",

        "Searching for periodic transit-like signals..."

    ];

    function startProcessingAnimation() {

        if (!analysisLoader) return;

        analysisLoader.classList.remove("hidden");

        processingStage = 0;

        const progressBar = $("analysisProgressBar");

        if (progressBar) progressBar.style.width = "5%";

        put("analysisStage", processingMessages[0]);

        if (processingTimer) clearInterval(processingTimer);

        if (reducedMotion) return;

        processingTimer = setInterval(() => {

            processingStage = Math.min(

                processingStage + 1,

                processingMessages.length - 1

            );

            put("analysisStage", processingMessages[processingStage]);

            if (progressBar) {

                progressBar.style.width =

                    `${Math.min(15 + processingStage * 17, 85)}%`;

            }

        }, 1000);

    }

    function stopProcessingAnimation() {

        if (processingTimer) {

            clearInterval(processingTimer);

            processingTimer = null;

        }

        const progressBar = $("analysisProgressBar");

        if (progressBar) progressBar.style.width = "100%";

        put("analysisStage", "Analysis completed!");

        setTimeout(() => {

            analysisLoader?.classList.add("hidden");

        }, 450);

    }

    function cancelProcessingAnimation() {

        if (processingTimer) {

            clearInterval(processingTimer);

            processingTimer = null;

        }

        analysisLoader?.classList.add("hidden");

    }

    // =========================================

    // 7. ANIMATED STATISTICS

    // =========================================

    function cancelCountAnimations() {

        activeCountAnimations.forEach(animation => {

            cancelAnimationFrame(animation);

        });

        activeCountAnimations = [];

    }

    function animateNumber(element, target, options = {}) {

        if (!element) return;

        const {

            decimals = 0,

            suffix = "",

            duration = 1200

        } = options;

        const numericTarget = Number(target);

        if (!Number.isFinite(numericTarget)) {

            element.textContent = "—";

            return;

        }

        if (reducedMotion) {

            element.textContent =

                fmt(numericTarget, decimals) + suffix;

            return;

        }

        const startTime = performance.now();

        function frame(now) {

            const progress = Math.min(

                (now - startTime) / duration,

                1

            );

            const eased = 1 - Math.pow(1 - progress, 3);

            const current = numericTarget * eased;

            element.textContent =

                fmt(current, decimals) + suffix;

            if (progress < 1) {

                const id = requestAnimationFrame(frame);

                activeCountAnimations.push(id);

            } else {

                element.textContent =

                    fmt(numericTarget, decimals) + suffix;

            }

        }

        const id = requestAnimationFrame(frame);

        activeCountAnimations.push(id);

        element.closest(".metric-card")?.classList.add(

            "metric-updated"

        );

    }

    // =========================================

    // 8. PREPROCESSING LIGHT-CURVE CHART

    // =========================================

    function drawLightCurve(data, animate = true) {

        const canvas = $("lightCurveChart");

        if (!canvas) return;

        const rect = canvas.getBoundingClientRect();

        if (!rect.width || !rect.height) return;

        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.floor(rect.width * dpr);

        canvas.height = Math.floor(rect.height * dpr);

        const chart = canvas.getContext("2d");

        chart.setTransform(dpr, 0, 0, dpr, 0, 0);

        const width = rect.width;

        const height = rect.height;

        const padding = {

            left: 55,

            right: 15,

            top: 20,

            bottom: 30

        };

        const points = data.preview_points;

        if (!Array.isArray(points) || points.length < 2) {

            chart.clearRect(0, 0, width, height);

            chart.fillStyle = "#a99fbb";

            chart.font = "12px Manrope, sans-serif";

            chart.fillText(

                "No light-curve preview data available.",

                15,

                height / 2

            );

            return;

        }

        const validPoints = points.filter(point =>

            Number.isFinite(Number(point.time)) &&

            Number.isFinite(Number(point.flux))

        );

        if (validPoints.length < 2) return;

        const times = validPoints.map(point => Number(point.time));

        const flux = validPoints.map(point => Number(point.flux));

        const minTime = Math.min(...times);

        const maxTime = Math.max(...times);

        const minFlux = Math.min(...flux);

        const maxFlux = Math.max(...flux);

        const fluxRange = (maxFlux - minFlux) || 0.001;

        const timeRange = (maxTime - minTime) || 1;

        const lowerFlux = minFlux - fluxRange * 0.1;

        const upperFlux = maxFlux + fluxRange * 0.1;

        const plotWidth = width - padding.left - padding.right;

        const plotHeight = height - padding.top - padding.bottom;

        const xAt = time =>

            padding.left +

            ((time - minTime) / timeRange) * plotWidth;

        const yAt = value =>

            padding.top +

            ((upperFlux - value) / (upperFlux - lowerFlux)) *

            plotHeight;

        if (activeChartAnimation !== null) {

            cancelAnimationFrame(activeChartAnimation);

            activeChartAnimation = null;

        }

        function drawFrame(progress) {

            chart.clearRect(0, 0, width, height);

            chart.strokeStyle = "rgba(190,165,230,0.14)";

            chart.lineWidth = 1;

            for (let i = 0; i < 5; i++) {

                const y = padding.top + i * plotHeight / 4;

                chart.beginPath();

                chart.moveTo(padding.left, y);

                chart.lineTo(width - padding.right, y);

                chart.stroke();

            }

            for (let i = 0; i < 5; i++) {

                const x = padding.left + i * plotWidth / 4;

                chart.beginPath();

                chart.moveTo(x, padding.top);

                chart.lineTo(x, height - padding.bottom);

                chart.stroke();

            }

            const visibleCount = Math.max(

                2,

                Math.ceil(progress * validPoints.length)

            );

            const visibleTimes = times.slice(0, visibleCount);

            const visibleFlux = flux.slice(0, visibleCount);

            const lastTime = visibleTimes[visibleTimes.length - 1];

            const cursorX = xAt(lastTime);

            const gradient = chart.createLinearGradient(

                0,

                padding.top,

                0,

                height - padding.bottom

            );

            gradient.addColorStop(0, "rgba(121,220,255,0.25)");

            gradient.addColorStop(1, "rgba(121,220,255,0.01)");

            chart.beginPath();

            visibleTimes.forEach((time, index) => {

                const x = xAt(time);

                const y = yAt(visibleFlux[index]);

                if (index === 0) chart.moveTo(x, y);

                else chart.lineTo(x, y);

            });

            chart.lineTo(cursorX, height - padding.bottom);

            chart.lineTo(padding.left, height - padding.bottom);

            chart.closePath();

            chart.fillStyle = gradient;

            chart.fill();

            chart.beginPath();

            visibleTimes.forEach((time, index) => {

                const x = xAt(time);

                const y = yAt(visibleFlux[index]);

                if (index === 0) chart.moveTo(x, y);

                else chart.lineTo(x, y);

            });

            chart.strokeStyle = "#8edfff";

            chart.lineWidth = 1.5;

            chart.shadowColor = "#67cfff";

            chart.shadowBlur = 7;

            chart.stroke();

            chart.shadowBlur = 0;

            if (progress < 1 && !reducedMotion) {

                const scanGradient = chart.createLinearGradient(

                    cursorX - 18,

                    0,

                    cursorX + 18,

                    0

                );

                scanGradient.addColorStop(

                    0,

                    "rgba(121,220,255,0)"

                );

                scanGradient.addColorStop(

                    0.5,

                    "rgba(121,220,255,0.12)"

                );

                scanGradient.addColorStop(

                    1,

                    "rgba(121,220,255,0)"

                );

                chart.fillStyle = scanGradient;

                chart.fillRect(

                    cursorX - 18,

                    padding.top,

                    36,

                    plotHeight

                );

                chart.strokeStyle = "#b6f3ff";

                chart.shadowColor = "#79dcff";

                chart.shadowBlur = 13;

                chart.lineWidth = 1.5;

                chart.beginPath();

                chart.moveTo(cursorX, padding.top);

                chart.lineTo(cursorX, height - padding.bottom);

                chart.stroke();

                chart.shadowBlur = 0;

            }

            chart.fillStyle = "#9389a8";

            chart.font = "9px DM Mono, monospace";

            chart.fillText(

                minTime.toFixed(1),

                padding.left,

                height - 8

            );

            chart.fillText(

                maxTime.toFixed(1),

                width - 55,

                height - 8

            );

            chart.fillText(

                upperFlux.toFixed(5),

                3,

                padding.top

            );

            chart.fillText(

                lowerFlux.toFixed(5),

                3,

                height - padding.bottom

            );

        }

        if (!animate || reducedMotion) {

            drawFrame(1);

            return;

        }

        const duration = 2600;

        const startTime = performance.now();

        function animateFrame(now) {

            const elapsed = now - startTime;

            const progress = Math.min(elapsed / duration, 1);

            const eased = 1 - Math.pow(1 - progress, 2);

            drawFrame(eased);

            if (progress < 1) {

                activeChartAnimation =

                    requestAnimationFrame(animateFrame);

            } else {

                activeChartAnimation = null;

                drawFrame(1);

            }

        }

        activeChartAnimation = requestAnimationFrame(animateFrame);

    }

    // =========================================

    // 9. PREPROCESSING RESULTS

    // =========================================

    function renderResults(data) {

        lastPayload = data;

        cancelCountAnimations();

        const total = first(data, [

            "total_rows",

            "total_observations",

            "total",

            "original_rows",

            "n_total"

        ]);

        const valid = first(data, [

            "valid_rows",

            "valid_observations",

            "valid",

            "n_valid"

        ]);

        const removed = first(data, [

            "removed_rows",

            "rows_removed",

            "removed",

            "n_removed"

        ]);

        const span = first(data, [

            "time_span",

            "time_span_days",

            "timespan_days"

        ]);

        const mean = first(data, ["mean_flux", "flux_mean"]);

        const std = first(data, [

            "std_flux",

            "flux_std",

            "standard_deviation"

        ]);

        const percentage = first(

            data,

            [

                "valid_percentage",

                "quality_percentage",

                "valid_percent"

            ],

            Number(total) > 0 && Number.isFinite(Number(valid))

                ? Number(valid) / Number(total) * 100

                : null

        );

        const filename = first(

            data,

            ["filename", "file_name"],

            selectedFile?.name || "Uploaded light curve"

        );

        put("resultFilename", filename);

        animateNumber($("overviewTotal"), total, {

            decimals: 0,

            duration: 1400

        });

        animateNumber($("overviewValid"), valid, {

            decimals: 0,

            duration: 1600

        });

        put("totalRows", fmt(total, 0));

        put("validRows", fmt(valid, 0));

        put("removedRows", fmt(removed, 0));

        put(

            "timeSpan",

            span === null ? "—" : `${fmt(span, 2)} days`

        );

        put("meanFlux", fmt(mean, 7));

        put("stdFlux", fmt(std, 7));

        const pct = percentage === null ? null : Number(percentage);

        animateNumber($("validPercentage"), pct, {

            decimals: 2,

            suffix: "%",

            duration: 1500

        });

        put(

            "qualityDescription",

            pct === null

                ? "Data quality summary"

                : pct >= 95

                    ? "Excellent data coverage"

                    : pct >= 80

                        ? "Good data coverage"

                        : "Review data quality"

        );

        const qualityBar = $("qualityBar");

        if (qualityBar) {

            qualityBar.style.width =

                `${Math.max(0, Math.min(100, pct || 0))}%`;

        }

        results?.classList.remove("hidden");

        showPage("analysisPage");

        requestAnimationFrame(() => {

            drawLightCurve(data, true);

        });

    }

    // =========================================

    // 10. BLS RESULTS AND PHASE-FOLDED CHART

    // =========================================

    function renderBLSResults(data) {

        const section = $("blsResults");

        if (!section) return;

        if (!data || data.status !== "success") {

            section.classList.add("hidden");

            return;

        }

        lastBLSData = data;

        console.log(

            "AstroDetect BLS phase preview:",

            data.phase_preview

        );

        put("blsPeriod", fmt(data.best_period_days, 6));

        put("blsDuration", fmt(data.transit_duration_hours, 3));

        put("blsDepth", fmt(data.transit_depth_ppm, 2));

        put("blsPower", fmt(data.bls_power, 6));

        put("blsSnr", fmt(data.depth_snr, 3));

        put("blsObservations", fmt(data.observations_used, 0));

// ==========================================

// CANDIDATE VALIDATION DISPLAY

// ==========================================

const validation = data.candidate_validation || {};

put(

    "candidateClassification",

    data.candidate_classification || validation.classification || "Not available"

);

put(

    "candidateExplanation",

    data.validation_explanation || validation.explanation || "No explanation available."

);

put(

    "validationChecks",

    `${data.validation_checks_passed ?? validation.passed_checks ?? 0} / ${data.validation_checks_total ?? validation.total_checks ?? 0}`

);

put(

    "validationMethod",

    validation.validation_type || "Preliminary rule-based screening"

);

put(

    "validationStatus",

    "Preliminary assessment"

);

        put("blsStatusTitle", "BLS analysis completed");

        put(

            "blsInterpretation",

            data.interpretation ||

            "A periodic transit-like signal was identified. Further validation is required."

        );

        section.classList.remove("hidden");

        requestAnimationFrame(() => {

            drawPhaseCurve(data.phase_preview || [], data);

        });

    }

    function drawPhaseCurve(points, candidate = {}) {

        const canvas = $("phaseCurveChart");

        if (!canvas) return;

        const rect = canvas.getBoundingClientRect();

        if (!rect.width || !rect.height) return;

        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        canvas.width = Math.floor(rect.width * dpr);

        canvas.height = Math.floor(rect.height * dpr);

        const chart = canvas.getContext("2d");

        chart.setTransform(dpr, 0, 0, dpr, 0, 0);

        const width = rect.width;

        const height = rect.height;

        chart.clearRect(0, 0, width, height);

        const validPoints = (Array.isArray(points) ? points : [])

            .filter(point =>

                Number.isFinite(Number(point.phase)) &&

                Number.isFinite(Number(point.flux))

            )

            .map(point => ({

                phase: Number(point.phase),

                flux: Number(point.flux)

            }))

            .sort((a, b) => a.phase - b.phase);

        if (validPoints.length < 2) {

            chart.fillStyle = "#a99fbb";

            chart.font = "12px Manrope, sans-serif";

            chart.fillText(

                "Phase-folded data is unavailable.",

                15,

                height / 2

            );

            return;

        }

        const phases = validPoints.map(point => point.phase);

        const fluxes = validPoints.map(point => point.flux);

        const minPhase = Math.min(...phases);

        const maxPhase = Math.max(...phases);

        const minFlux = Math.min(...fluxes);

        const maxFlux = Math.max(...fluxes);

        const fluxRange = maxFlux - minFlux || 0.001;

        const padding = {

            left: 60,

            right: 20,

            top: 25,

            bottom: 40

        };

        const plotWidth = width - padding.left - padding.right;

        const plotHeight = height - padding.top - padding.bottom;

        if (plotWidth <= 0 || plotHeight <= 0) return;

        const lowerFlux = minFlux - fluxRange * 0.12;

        const upperFlux = maxFlux + fluxRange * 0.12;

        const xAt = phase =>

            padding.left +

            ((phase - minPhase) / (maxPhase - minPhase || 1)) *

            plotWidth;

        const yAt = flux =>

            padding.top +

            ((upperFlux - flux) / (upperFlux - lowerFlux)) *

            plotHeight;

        // Grid

        chart.strokeStyle = "rgba(190,165,230,0.15)";

        chart.lineWidth = 1;

        for (let i = 0; i <= 4; i++) {

            const y = padding.top + i * plotHeight / 4;

            chart.beginPath();

            chart.moveTo(padding.left, y);

            chart.lineTo(width - padding.right, y);

            chart.stroke();

            const x = padding.left + i * plotWidth / 4;

            chart.beginPath();

            chart.moveTo(x, padding.top);

            chart.lineTo(x, height - padding.bottom);

            chart.stroke();

        }

        // Shade the predicted transit window around phase zero.

        // This is a model-predicted window, not proof of a transit.

        const period = Number(candidate.best_period_days);

        const duration = Number(candidate.transit_duration_days);

        if (

            Number.isFinite(period) &&

            period > 0 &&

            Number.isFinite(duration) &&

            duration > 0

        ) {

            const halfWidth = duration / (2 * period);

            const startPhase = Math.max(minPhase, -halfWidth);

            const endPhase = Math.min(maxPhase, halfWidth);

            if (endPhase > startPhase) {

                chart.fillStyle = "rgba(180,110,255,0.13)";

                chart.fillRect(

                    xAt(startPhase),

                    padding.top,

                    xAt(endPhase) - xAt(startPhase),

                    plotHeight

                );

                chart.strokeStyle = "rgba(190,145,255,0.8)";

                chart.setLineDash([5, 4]);

                [startPhase, endPhase].forEach(phase => {

                    chart.beginPath();

                    chart.moveTo(xAt(phase), padding.top);

                    chart.lineTo(xAt(phase), height - padding.bottom);

                    chart.stroke();

                });

                chart.setLineDash([]);

            }

        }

        // Individual observations as scatter points.

        chart.fillStyle = "#8edfff";

        validPoints.forEach(point => {

            chart.beginPath();

            chart.arc(

                xAt(point.phase),

                yAt(point.flux),

                2,

                0,

                Math.PI * 2

            );

            chart.fill();

        });

        // Mark phase zero, the predicted transit center.

        if (minPhase <= 0 && maxPhase >= 0) {

            chart.strokeStyle = "rgba(255,210,130,0.8)";

            chart.setLineDash([4, 4]);

            chart.beginPath();

            chart.moveTo(xAt(0), padding.top);

            chart.lineTo(xAt(0), height - padding.bottom);

            chart.stroke();

            chart.setLineDash([]);

        }

        // Axis labels

        chart.fillStyle = "#aaa0bd";

        chart.font = "10px DM Mono, monospace";

        chart.fillText(

            minPhase.toFixed(2),

            padding.left,

            height - 12

        );

        chart.fillText(

            maxPhase.toFixed(2),

            width - 55,

            height - 12

        );

        chart.fillText(

            upperFlux.toFixed(5),

            3,

            padding.top

        );

        chart.fillText(

            lowerFlux.toFixed(5),

            3,

            height - padding.bottom

        );

        chart.fillStyle = "#d6c4ff";

        chart.font = "11px Manrope, sans-serif";

        chart.fillText(

            "Phase",

            width / 2 - 15,

            height - 2

        );

    }

    // =========================================

    // 11. RESET BLS DISPLAY

    // =========================================

    function resetBLSResults() {

        lastBLSData = null;

        $("blsResults")?.classList.add("hidden");

        [

            "blsPeriod",

            "blsDuration",

            "blsDepth",

            "blsPower",

            "blsSnr",

            "blsObservations"

        ].forEach(id => put(id, "—"));

        put("blsStatusTitle", "BLS analysis pending");

        put(

            "blsInterpretation",

            "Searching for periodic transit-like signals."

        );

        // RESET CANDIDATE VALIDATION

put("candidateClassification", "Awaiting validation");

put("candidateExplanation", "Candidate assessment will appear after BLS analysis.");

put("validationChecks", "—");

put("validationMethod", "Rule-based screening");

put("validationStatus", "Pending");

        const canvas = $("phaseCurveChart");

        if (canvas) {

            const chart = canvas.getContext("2d");

            chart?.clearRect(0, 0, canvas.width, canvas.height);

        }

    }

    // =========================================

    // 12. COMPLETE ANALYSIS WORKFLOW

    // =========================================

    uploadButton?.addEventListener("click", async () => {

        if (!selectedFile) {

            setMessage("Please choose a CSV file first.", true);

            return;

        }

        if (!selectedFile.name.toLowerCase().endsWith(".csv")) {

            setMessage("Please upload a CSV file.", true);

            return;

        }

        const originalText = uploadButton.innerHTML;

        uploadButton.disabled = true;

        uploadButton.textContent = "Analyzing...";

        results?.classList.add("hidden");

        resetBLSResults();

        lastPayload = null;

        setMessage("Preparing astronomical light-curve analysis...");

        startProcessingAnimation();

        let preprocessingSucceeded = false;

        try {

            // STEP 1: PREPROCESSING

            const preprocessingForm = new FormData();

            preprocessingForm.append("file", selectedFile);

            const preprocessingResponse = await fetch(

                "http://127.0.0.1:8000/upload-lightcurve",

                {

                    method: "POST",

                    body: preprocessingForm

                }

            );

            const preprocessingData =

                await readResponse(preprocessingResponse);

            if (preprocessingData.status !== "success") {

                throw new Error(

                    "The server did not return successful preprocessing results."

                );

            }

            preprocessingSucceeded = true;

            renderResults(preprocessingData);

            // STEP 2: BLS DETECTION

            put(

                "analysisStage",

                "Searching for periodic transit-like signals..."

            );

            setMessage(

                "Preprocessing completed. Running BLS transit detection..."

            );

            const blsForm = new FormData();

            blsForm.append("file", selectedFile);

            const blsResponse = await fetch(

            "http://127.0.0.1:8000/detect-transit",

                {

                    method: "POST",

                    body: blsForm

                }

            );

            const blsData = await readResponse(blsResponse);

            if (blsData.status !== "success") {

                throw new Error(

                    "BLS detection did not return successful results."

                );

            }

            // STEP 3: DISPLAY RESULTS

            renderBLSResults(blsData);

            stopProcessingAnimation();

            setMessage(

                "Preprocessing and BLS transit analysis completed successfully."

            );

        } catch (error) {

            console.error("AstroDetect analysis error:", error);

            cancelProcessingAnimation();

            if (preprocessingSucceeded) {

                results?.classList.remove("hidden");

                $("blsResults")?.classList.remove("hidden");

                put("blsStatusTitle", "BLS detection unavailable");

                put(

                    "blsInterpretation",

                    error.message ||

                    "Unable to complete the BLS search for this dataset."

                );

                setMessage(

                    "Preprocessing completed, but BLS detection could not finish: " +

                    error.message,

                    true

                );

            } else {

                results?.classList.add("hidden");

                setMessage(

                    error.message ||

                    "Something went wrong while processing the file.",

                    true

                );

            }

        } finally {

            uploadButton.disabled = false;

            uploadButton.innerHTML = originalText;

        }

    });

    // =========================================

    // 13. RESPONSIVE CHARTS

    // =========================================

    let resizeTimer = null;

    window.addEventListener("resize", () => {

        clearTimeout(resizeTimer);

        resizeTimer = setTimeout(() => {

            if (

                !$("analysisPage")?.classList.contains("active")

            ) {

                return;

            }

            if (lastPayload && !results?.classList.contains("hidden")) {

                drawLightCurve(lastPayload, false);

            }

            if (

                lastBLSData &&

                !$("blsResults")?.classList.contains("hidden")

            ) {

                drawPhaseCurve(lastBLSData.phase_preview || [], lastBLSData);

            }

        }, 150);

    });

    // =========================================

    // 14. INITIALIZE APPLICATION

    // =========================================

    showPage("overviewPage");

})();

