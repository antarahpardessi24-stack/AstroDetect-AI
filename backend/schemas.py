
from pydantic import BaseModel


class LightCurvePoint(BaseModel):
    time: float
    flux: float


class LightCurveResponse(BaseModel):
    status: str
    filename: str

    total_rows: int
    valid_rows: int
    removed_rows: int

    time_start: float
    time_end: float
    time_span: float

    mean_flux: float
    median_flux: float
    std_flux: float
    min_flux: float
    max_flux: float

    preview_points: list[LightCurvePoint]
