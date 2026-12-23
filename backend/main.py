
import asyncio
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from preprocessing import process_lightcurve
from bls_detection import detect_transit


# ==========================================
# ASTRODETECT AI APPLICATION
# ==========================================

app = FastAPI(
    title="AstroDetect AI API",
    description=(
        "API for uploading, preprocessing and "
        "analysing astronomical light curves "
        "for potential exoplanet signals."
    ),
    version="1.2.0",
)


# ==========================================
# HOME ENDPOINT
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to AstroDetect AI API",
        "project": "AstroDetect AI",
        "documentation": "/docs",
        "dashboard": "/app/",
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "AstroDetect AI",
        "version": "1.2.0",
    }


# ==========================================
# LIGHT CURVE UPLOAD AND PREPROCESSING
# ==========================================

@app.post("/upload-lightcurve")
async def upload_lightcurve(
    file: UploadFile = File(...)
):
    if (
        not file.filename
        or not file.filename.lower().endswith(".csv")
    ):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file.",
        )

    try:
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty.",
            )

        if len(file_bytes) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 20 MB.",
            )

        result = process_lightcurve(file_bytes)
        result["filename"] = file.filename

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()


# ==========================================
# BLS EXOPLANET TRANSIT DETECTION
# ==========================================

@app.post("/detect-transit")
async def detect_transit_endpoint(
    file: UploadFile = File(...)
):
    if (
        not file.filename
        or not file.filename.lower().endswith(".csv")
    ):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file.",
        )

    try:
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty.",
            )

        if len(file_bytes) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File is too large. Maximum size is 20 MB.",
            )

        # Run CPU-intensive BLS outside the event loop.
        result = await asyncio.to_thread(
            detect_transit,
            file_bytes
        )

        result["filename"] = file.filename

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()


# ==========================================
# FRONTEND CONFIGURATION
# ==========================================

FRONTEND_DIR = (
    Path(__file__).resolve().parent.parent
    / "frontend"
)

if not FRONTEND_DIR.exists():
    raise RuntimeError(
        f"Frontend directory not found: {FRONTEND_DIR}"
    )

app.mount(
    "/app",
    StaticFiles(
        directory=FRONTEND_DIR,
        html=True,
    ),
    name="frontend",
)
