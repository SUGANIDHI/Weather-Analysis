import pandas as pd
from sqlalchemy.orm import Session
from app.database import engine, create_tables, WeatherData, SessionLocal
import os


def load_csv_to_db(csv_path: str):
    """Load CSV data into SQLite database"""
    
    print("Creating tables...")
    create_tables()
    
    print(f"Reading CSV from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Convert datetime column
    df['datetime_utc'] = pd.to_datetime(df['datetime_utc'])
    
    # Rename columns to match database schema (remove underscore prefix)
    column_mapping = {col: col[1:] if col.startswith('_') else col 
                     for col in df.columns}
    df.rename(columns=column_mapping, inplace=True)
    
    print(f"Loading {len(df)} records into database...")
    
    # Insert data in chunks for better performance
    chunk_size = 1000
    db = SessionLocal()
    
    try:
        for i in range(0, len(df), chunk_size):
            chunk = df.iloc[i:i+chunk_size]
            records = chunk.to_dict('records')
            
            db.bulk_insert_mappings(WeatherData, records)
            db.commit()
            
            print(f"Inserted {min(i+chunk_size, len(df))}/{len(df)} records")
        
        print("✅ Data loaded successfully!")
        
        # Print summary
        total_records = db.query(WeatherData).count()
        print(f"\nTotal records in database: {total_records}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error loading data: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    # Path to CSV file
    csv_file = "./data/clean_weather_data.csv"
    
    if not os.path.exists(csv_file):
        print(f"❌ CSV file not found: {csv_file}")
        print("Please place clean_weather_data.csv in the data/ folder")
    else:
        load_csv_to_db(csv_file)