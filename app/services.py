from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime
from typing import List, Optional
import calendar

from .database import WeatherData
from .schemas import WeatherResponse, WeatherDetailResponse, MonthlyTempStats


def get_weather_by_date(db: Session, date: str) -> List[WeatherData]:
    """Get weather details for a specific date"""
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
        return db.query(WeatherData).filter(
            func.date(WeatherData.datetime_utc) == target_date
        ).all()
    except ValueError:
        return []


def get_weather_by_month(db: Session, year: int, month: int) -> List[WeatherData]:
    """Get weather details for a specific month and year"""
    return db.query(WeatherData).filter(
        extract('year', WeatherData.datetime_utc) == year,
        extract('month', WeatherData.datetime_utc) == month
    ).all()


def get_weather_by_month_across_years(db: Session, month: int) -> List[WeatherData]:
    """Get weather details for a specific month across all years"""
    return db.query(WeatherData).filter(
        extract('month', WeatherData.datetime_utc) == month
    ).all()


def get_monthly_temp_stats(db: Session, year: int) -> List[MonthlyTempStats]:
    """Get high, median, and min temperature for each month of a given year"""
    stats = []
    
    for month in range(1, 13):
        # Get all temperatures for the month
        temps = db.query(WeatherData.tempm).filter(
            extract('year', WeatherData.datetime_utc) == year,
            extract('month', WeatherData.datetime_utc) == month
        ).all()
        
        if temps:
            temp_values = [t[0] for t in temps if t[0] is not None]
            
            if temp_values:
                temp_values.sort()
                n = len(temp_values)
                median = temp_values[n // 2] if n % 2 == 1 else (temp_values[n // 2 - 1] + temp_values[n // 2]) / 2
                
                stats.append(MonthlyTempStats(
                    year=year,
                    month=month,
                    month_name=calendar.month_name[month],
                    high_temp=max(temp_values),
                    median_temp=round(median, 2),
                    min_temp=min(temp_values)
                ))
    
    return stats


def get_all_years(db: Session) -> List[int]:
    """Get list of all years in the database"""
    years = db.query(
        extract('year', WeatherData.datetime_utc).label('year')
    ).distinct().order_by('year').all()
    
    return [int(year[0]) for year in years]