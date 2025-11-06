from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class WeatherResponse(BaseModel):
    datetime_utc: datetime
    conds: str
    tempm: float
    hum: float
    pressurem: float
    
    class Config:
        from_attributes = True

class TemperatureStats(BaseModel):
    year: int
    month: int
    month_name: str
    high_temp: float
    median_temp: float
    min_temp: float