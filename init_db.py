import pandas as pd
from sqlalchemy.orm import Session
from app.database import engine, Base, WeatherData
import os
import sys

def init_database():
    """Initialize database and load CSV data"""
    print("=" * 60)
    print("Weather Database Initialization")
    print("=" * 60)
    
    print("\n📋 Step 1: Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return
    
    # Path to CSV file
    csv_path = os.path.join(os.path.dirname(__file__), "data", "clean_weather_data.csv")
    
    if not os.path.exists(csv_path):
        print(f"\n❌ Error: CSV file not found at {csv_path}")
        print(f"   Please ensure 'clean_weather_data.csv' is in the 'data' folder")
        return
    
    print(f"\n📂 Step 2: Loading data from CSV...")
    print(f"   File: {csv_path}")
    
    try:
        df = pd.read_csv(csv_path)
        print(f"✅ CSV loaded successfully: {len(df)} rows")
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return
    
    # Convert datetime column
    print("\n🔄 Step 3: Processing data...")
    try:
        df['datetime_utc'] = pd.to_datetime(df['datetime_utc'])
        
        # Remove underscore prefix from column names (if they exist)
        df.columns = [col.lstrip('_') for col in df.columns]
        
        print("✅ Data processed successfully")
        print(f"   Columns: {', '.join(df.columns[:5])}...")
        print(f"   Date range: {df['datetime_utc'].min()} to {df['datetime_utc'].max()}")
    except Exception as e:
        print(f"❌ Error processing data: {e}")
        return
    
    # Create session
    session = Session(bind=engine)
    
    try:
        # Check if data already exists
        existing_count = session.query(WeatherData).count()
        
        if existing_count > 0:
            print(f"\n⚠️  Database already contains {existing_count} records.")
            response = input("   Do you want to clear and reload? (yes/no): ")
            if response.lower() != 'yes':
                print("\n🚫 Operation cancelled.")
                return
            
            print("\n🗑️  Clearing existing data...")
            session.query(WeatherData).delete()
            session.commit()
            print("✅ Existing data cleared")
        
        # Insert data in batches
        print(f"\n💾 Step 4: Inserting {len(df)} records into database...")
        batch_size = 1000
        total_records = len(df)
        
        for i in range(0, total_records, batch_size):
            batch = df.iloc[i:i+batch_size]
            records = batch.to_dict('records')
            
            session.bulk_insert_mappings(WeatherData, records)
            session.commit()
            
            progress = min(i+batch_size, total_records)
            percentage = (progress / total_records) * 100
            print(f"   Progress: {progress}/{total_records} ({percentage:.1f}%)")
        
        print("\n" + "=" * 60)
        print(f"✅ SUCCESS! {total_records} records loaded into database")
        print("=" * 60)
        print("\n🚀 You can now run the API with:")
        print("   uvicorn app.main:app --reload")
        print("\n📖 API docs will be available at:")
        print("   http://localhost:8000/docs")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error loading data: {e}")
        print(f"   Error type: {type(e).__name__}")
        session.rollback()
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    init_database()