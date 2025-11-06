from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.database import WeatherData
from app.schemas import WeatherResponse, TemperatureStats
from datetime import datetime
from typing import List, Optional
import statistics

class WeatherService:
    
    @staticmethod
    def get_weather_by_date(db: Session, date: str) -> List[WeatherData]:
        """Get weather details for a specific date"""
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
            
            results = db.query(WeatherData).filter(
                func.date(WeatherData.datetime_utc) == target_date
            ).all()
            
            return results
        except Exception as e:
            print(f"Error in get_weather_by_date: {e}")
            raise
    
    @staticmethod
    def get_weather_by_month(db: Session, year: int, month: int) -> List[WeatherData]:
        """Get weather details for a specific month and year"""
        try:
            results = db.query(WeatherData).filter(
                extract('year', WeatherData.datetime_utc) == year,
                extract('month', WeatherData.datetime_utc) == month
            ).all()
            
            return results
        except Exception as e:
            print(f"Error in get_weather_by_month: {e}")
            raise
    
    @staticmethod
    def get_weather_by_month_all_years(db: Session, month: int) -> List[WeatherData]:
        """Get weather details for a specific month across all years"""
        try:
            results = db.query(WeatherData).filter(
                extract('month', WeatherData.datetime_utc) == month
            ).all()
            
            return results
        except Exception as e:
            print(f"Error in get_weather_by_month_all_years: {e}")
            raise
    
    @staticmethod
    def get_temperature_stats_by_month(db: Session, year: int, month: int) -> Optional[TemperatureStats]:
        """Get high, median, and minimum temperature for a specific month"""
        try:
            temps = db.query(WeatherData.tempm).filter(
                extract('year', WeatherData.datetime_utc) == year,
                extract('month', WeatherData.datetime_utc) == month,
                WeatherData.tempm.isnot(None)
            ).all()
            
            if not temps:
                return None
            
            temp_values = [t[0] for t in temps]
            
            # Month names
            month_names = ["", "January", "February", "March", "April", "May", "June",
                          "July", "August", "September", "October", "November", "December"]
            
            return TemperatureStats(
                year=year,
                month=month,
                month_name=month_names[month],
                high_temp=round(max(temp_values), 2),
                median_temp=round(statistics.median(temp_values), 2),
                min_temp=round(min(temp_values), 2)
            )
        except Exception as e:
            print(f"Error in get_temperature_stats_by_month: {e}")
            raise
    
    @staticmethod
    def get_all_months_temperature_stats(db: Session, year: int) -> List[TemperatureStats]:
        """Get temperature stats for all months in a given year"""
        try:
            stats = []
            
            for month in range(1, 13):
                month_stats = WeatherService.get_temperature_stats_by_month(db, year, month)
                if month_stats:
                    stats.append(month_stats)
            
            return stats
        except Exception as e:
            print(f"Error in get_all_months_temperature_stats: {e}")
            raise
    
    @staticmethod
    def get_available_years(db: Session) -> List[int]:
        """Get list of all years available in the database"""
        try:
            years = db.query(
                extract('year', WeatherData.datetime_utc).label('year')
            ).distinct().order_by('year').all()
            
            return [int(year[0]) for year in years]
        except Exception as e:
            print(f"Error in get_available_years: {e}")
            raise