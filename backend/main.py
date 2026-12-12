from fastapi import FastAPI,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from database import engine,SessionLocal 
import models

# Think of the full scenario how the main.py would look like.
# App instance
app = FastAPI()

# Storage From Where we will return and store the data.abs

models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# BaseModel inherited into a validation class for request and response body and parameters.

class trainsCreate(BaseModel):
    train_id:str
    train_name:str
    train_route:str

class telemetryData(BaseModel):
    train_id:str
    latitude:float
    longitude:float
    speed_kmh:float = Field(ge=0) # Speed Cant be -ve so add a check here.

# Now which 4 endpoints are we going to make: 1.POST: trains,GET trains,POST:Telemetry,GET:Telemetry/train_id 
@app.post("/trains/")
async def addTrainEntries(train:trainsCreate,db:Session = Depends(get_db)):

    existing_train = db.query(models.Train).filter(models.Train.train_id == train.train_id).first()

    if existing_train:
        raise HTTPException(status_code=400,detail="Train Already Exist")
    
    new_train = models.Train(train_id = train.train_id,name = train.train_name,route_name = train.train_route)

    db.add(new_train)
    db.commit()
    db.refresh(new_train)
    return new_train
    

@app.get("/trains")
async def get_All_Trains_Det(db : Session = Depends(get_db)):
    return db.query(models.Train).all()

@app.post("/telemetry")
async def addTelemetryData(telemetry:telemetryData, db : Session = Depends(get_db)):

    trainExist = db.query(models.Train).filter(models.Train.train_id == telemetry.train_id).first()

    if trainExist == None:
        raise HTTPException(status_code=404,detail="Train Does Not Exist")
    else:
        if(telemetry.speed_kmh > 120):
            entryAlt = models.Alert(train_id = telemetry.train_id,alert_type = "OVERSPEEDING",speed_kmh = telemetry.speed_kmh)
            db.add(entryAlt)
            db.commit()
            db.refresh(entryAlt)

        if(telemetry.speed_kmh == 0.0):
            entryAlt = models.Alert(train_id = telemetry.train_id,alert_type = "UNEXPECTED HALT",speed_kmh = telemetry.speed_kmh)
            db.add(entryAlt)
            db.commit()
            db.refresh(entryAlt)

        entry = models.TelemetryLogs(train_id = telemetry.train_id,longitude = telemetry.longitude,latitude = telemetry.latitude ,speed_kmh = telemetry.speed_kmh)
        
        db.add(entry)
        db.commit()
        db.refresh(entry)

        return {"Status" : "Recorded", "Train_id" : telemetry.train_id}

@app.get("/telemetry/{train_id}")
async def get_telemetry_for_trains(train_id:str , db : Session = Depends(get_db)): #Here Train id is an path parameter.

    trainEx = db.query(models.TelemetryLogs).filter(models.TelemetryLogs.train_id == train_id).order_by(models.TelemetryLogs.id.desc()).first()

    if trainEx == None:
        raise HTTPException(status_code=404,detail="No Telemetry data found for this Train.!!!")
    else:
        return {"latitude":trainEx.latitude,"longitude":trainEx.longitude}

@app.get("/alerts")
async def get_Alerts(train_id:str | None = None ,  db : Session = Depends(get_db)): # This is a query Parameter here !!

    if( train_id ):
        return db.query(models.Alert).filter(models.Alert.train_id == train_id).all()
    
    return db.query(models.Alert).all()


