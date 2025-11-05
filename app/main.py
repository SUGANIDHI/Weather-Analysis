from fastapi import FastAPI, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from .database import get_db
from .schemas import WeatherResponse, WeatherDetailResponse, MonthlyTempStats
from . import services

app = FastAPI(
    title="Weather API",
    description="API for Delhi weather data (1996-2016)",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Weather API",
        "endpoints": {
            "GET /weather/date/{date}": "Get weather for specific date (YYYY-MM-DD)",
            "GET /weather/month": "Get weather for specific month (query params: year, month)",
            "GET /weather/month/{month}": "Get weather for a month across all years",
            "GET /weather/stats/{year}": "Get monthly temperature stats for a year",
            "GET /years": "Get list of available years"
        }
    }


@app.get("/weather/date/{date}", response_model=List[WeatherResponse])
def get_weather_by_date(date: str, db: Session = Depends(get_db)):
    """
    Get weather details for a specific date
    
    - **date**: Date in YYYY-MM-DD format (e.g., 2015-06-15)
    """
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    weather_data = services.get_weather_by_date(db, date)
    
    if not weather_data:
        raise HTTPException(status_code=404, detail="No data found for this date")
    
    return weather_data


@app.get("/weather/month", response_model=List[WeatherResponse])
def get_weather_by_month(
    year: int = Query(..., description="Year (e.g., 2015)"),
    month: int = Query(..., ge=1, le=12, description="Month (1-12)"),
    db: Session = Depends(get_db)
):
    """
    Get weather details for a specific month and year
    
    - **year**: Year (e.g., 2015)
    - **month**: Month number (1-12)
    """
    weather_data = services.get_weather_by_month(db, year, month)
    
    if not weather_data:
        raise HTTPException(
            status_code=404, 
            detail=f"No data found for {year}-{month:02d}"
        )
    
    return weather_data


@app.get("/weather/month/{month}", response_model=List[WeatherResponse])
def get_weather_by_month_all_years(
    month: int = Path(..., ge=1, le=12, description="Month (1-12)"),
    db: Session = Depends(get_db)
):
    """
    Get weather details for a specific month across all years
    
    - **month**: Month number (1-12)
    """
    weather_data = services.get_weather_by_month_across_years(db, month)
    
    if not weather_data:
        raise HTTPException(status_code=404, detail=f"No data found for month {month}")
    
    return weather_data


@app.get("/weather/stats/{year}", response_model=List[MonthlyTempStats])
def get_monthly_temperature_stats(year: int, db: Session = Depends(get_db)):
    """
    Get high, median, and minimum temperature for each month of a given year
    
    - **year**: Year (e.g., 2015)
    """
    stats = services.get_monthly_temp_stats(db, year)
    
    if not stats:
        raise HTTPException(status_code=404, detail=f"No data found for year {year}")
    
    return stats


@app.get("/years", response_model=List[int])
def get_available_years(db: Session = Depends(get_db)):
    """Get list of all years available in the database"""
    years = services.get_all_years(db)
    
    if not years:
        raise HTTPException(status_code=404, detail="No data found in database")
    
    return years