import os
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Get the base directory for production (works on Render and locally)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "weather.db")

# Ensure data directory exists
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Database URL with absolute path
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# Create engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


# Weather model - matching your actual CSV structure
class WeatherData(Base):
    __tablename__ = "weather_data"
    
    id = Column(Integer, primary_key=True, index=True)
    datetime_utc = Column(DateTime, index=True, nullable=False)
    conds = Column(String)
    dewptm = Column(Float)
    fog = Column(Integer)
    hail = Column(Integer)
    heatindexm = Column(Float)
    hum = Column(Float)
    precipm = Column(Float, nullable=True)
    pressurem = Column(Float)
    rain = Column(Integer)
    snow = Column(Integer)
    tempm = Column(Float)
    thunder = Column(Integer)
    tornado = Column(Integer)
    vism = Column(Float)
    wdird = Column(Float)
    wdire = Column(String)
    wgustm = Column(Float)
    windchillm = Column(Float)
    wspdm = Column(Float)


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Create tables
def create_tables():
    Base.metadata.create_all(bind=engine)