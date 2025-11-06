from fastapi import FastAPI, Depends, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db, create_tables
from app.services import WeatherService
from app.schemas import WeatherResponse, TemperatureStats
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Weather API",
    description="API for Delhi weather data (1996-2016)",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables on startup
@app.on_event("startup")
def startup_event():
    logger.info("Starting up application...")
    create_tables()
    logger.info("Database tables created/verified")

@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "message": "Delhi Weather API",
        "version": "1.0.0",
        "endpoints": {
            "weather_by_date": "/weather/date/{date}",
            "weather_by_month": "/weather/month?year=YYYY&month=MM",
            "weather_by_month_all_years": "/weather/month/{month}",
            "temperature_stats_year": "/weather/stats/{year}",
            "available_years": "/years"
        }
    }

@app.get("/weather/date/{date}", response_model=List[WeatherResponse])
def get_weather_by_date(
    date: str = Path(..., description="Date in YYYY-MM-DD format (e.g., 2015-06-15)"),
    db: Session = Depends(get_db)
):
    """
    Get weather details for a specific date
    
    - **date**: Date in YYYY-MM-DD format (e.g., 2015-06-15)
    
    Returns weather condition, temperature, humidity, and pressure for all records on that date.
    """
    try:
        logger.info(f"Fetching weather data for date: {date}")
        results = WeatherService.get_weather_by_date(db, date)
        
        if not results:
            logger.warning(f"No weather data found for date: {date}")
            raise HTTPException(status_code=404, detail=f"No weather data found for date: {date}")
        
        logger.info(f"Found {len(results)} records for date: {date}")
        return results
    except ValueError as e:
        logger.error(f"Invalid date format: {date}")
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching weather by date: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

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
    
    Returns all weather records for that month and year.
    """
    try:
        logger.info(f"Fetching weather data for {year}-{month:02d}")
        results = WeatherService.get_weather_by_month(db, year, month)
        
        if not results:
            logger.warning(f"No weather data found for {year}-{month:02d}")
            raise HTTPException(status_code=404, detail=f"No weather data found for {year}-{month:02d}")
        
        logger.info(f"Found {len(results)} records for {year}-{month:02d}")
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching weather by month: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/weather/month/{month}", response_model=List[WeatherResponse])
def get_weather_by_month_all_years(
    month: int = Path(..., ge=1, le=12, description="Month (1-12)"),
    db: Session = Depends(get_db)
):
    """
    Get weather details for a specific month across all years
    
    - **month**: Month number (1-12)
    
    Returns all weather records for that month across all available years (1996-2016).
    """
    try:
        logger.info(f"Fetching weather data for month {month} across all years")
        results = WeatherService.get_weather_by_month_all_years(db, month)
        
        if not results:
            logger.warning(f"No weather data found for month {month}")
            raise HTTPException(status_code=404, detail=f"No weather data found for month {month}")
        
        logger.info(f"Found {len(results)} records for month {month}")
        return results
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching weather by month (all years): {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/weather/stats/{year}", response_model=List[TemperatureStats])
def get_monthly_temperature_stats(
    year: int = Path(..., description="Year (e.g., 2015)"),
    db: Session = Depends(get_db)
):
    """
    Get high, median, and minimum temperature for each month of a given year
    
    - **year**: Year (e.g., 2015)
    
    Returns temperature statistics for all 12 months.
    """
    try:
        logger.info(f"Fetching temperature stats for year {year}")
        stats = WeatherService.get_all_months_temperature_stats(db, year)
        
        if not stats:
            logger.warning(f"No temperature data found for year {year}")
            raise HTTPException(status_code=404, detail=f"No temperature data found for year: {year}")
        
        logger.info(f"Found stats for {len(stats)} months in year {year}")
        return stats
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching temperature stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/years", response_model=List[int])
def get_available_years(db: Session = Depends(get_db)):
    """
    Get list of all years available in the database
    
    Returns a list of years for which weather data is available.
    """
    try:
        logger.info("Fetching available years")
        years = WeatherService.get_available_years(db)
        
        if not years:
            logger.warning("No years found in database")
            raise HTTPException(status_code=404, detail="No data available in database")
        
        logger.info(f"Found {len(years)} years of data")
        return years
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching available years: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")