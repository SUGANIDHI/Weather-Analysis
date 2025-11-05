from pydantic import BaseModel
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


class WeatherDetailResponse(BaseModel):
    datetime_utc: datetime
    conds: str
    dewptm: float
    fog: int
    hail: int
    heatindexm: float
    hum: float
    precipm: Optional[float]
    pressurem: float
    rain: int
    snow: int
    tempm: float
    thunder: int
    tornado: int
    vism: float
    wdird: float
    wdire: str
    wgustm: float
    windchillm: float
    wspdm: float
    
    class Config:
        from_attributes = True


class MonthlyTempStats(BaseModel):
    year: int
    month: int
    month_name: str
    high_temp: float
    median_temp: float
    min_temp: float