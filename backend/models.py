from datetime import datetime # we need this because we want to know the timestapms when telemetry and other things are generated.
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey #For SQLAlchemy.
from database import Base # Base class is imported so that SQLAlchemy knows it represents a DB Table.

class Train(Base):
    __tablename__ = "trains"

    train_id = Column(String,primary_key=True,index=True)
    name = Column(String,nullable=False)
    route_name = Column(String,nullable=False)
    status = Column(String,default="ACTIVE")

class TelemetryLogs(Base):
    __tablename__ = "telemetry_logs"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    train_id = Column(String,ForeignKey('trains.train_id'),index=True)
    longitude = Column(Float,nullable=False)
    latitude = Column(Float,nullable=False)
    speed_kmh = Column(Float,nullable=False)
    recorded_at = Column(DateTime,default=datetime.utcnow())

class Alert(Base):
    __tablename__ = "alert"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    train_id = Column(String,ForeignKey("trains.train_id"),index=True)
    alert_type = Column(String,nullable=False) 
    speed_kmh = Column(Float,nullable=False) 
    is_resolved = Column(Boolean,default=False) 
    created_at = Column(DateTime,default=datetime.utcnow())
    