import time
import random
import requests

BASE_URL = "http://127.0.0.1:8000"

COORIDOR_WAYPOINTS = [
    {"lat":28.6429,"lon":77.2191},#Delhi
    {"lat":28.6692,"lon":77.4538},#Ghazibad
    {"lat":27.8974,"lon":78.0880},#Alighar
    {"lat":26.4499,"lon":80.3319},#Kanpur
]

TRAINS = [
    {"train_id":"EXP-12004","train_name":"Lucknow Swarna Shatabdi","train_route":"NDLS-CNB"},
    {"train_id":"EXP-12302","train_name":"Hawrah Rajdhani Express","train_route":"NDLS-CNB"},
]

def register_train():
    for train in TRAINS:
        response = requests.post(f"{BASE_URL}/trains/",json = train)
        print(f"Register {train['train_id']}:Status {response.status_code}")

def run_simulation():
    register_train()
    step = 0

    while True:
        current_point = COORIDOR_WAYPOINTS[step % len(COORIDOR_WAYPOINTS)]

        for train in TRAINS:
            # 15% chance of overspeeding
            roll = random.random()

            if roll < 0.15:
                speed = round(random.uniform(125.0,145.0),1)
            elif roll < 0.25:
                speed = 0.0
            else:
                speed = round(random.uniform(75.0,115.0),1)
            
            payload = {
                "train_id":train["train_id"],
                "latitude":current_point['lat']+random.uniform(-0.005,0.005),
                "longitude":current_point['lon']+random.uniform(-0.005,0.005),
                "speed_kmh": speed
            }

            res = requests.post(f"{BASE_URL}/telemetry/",json = payload)
            print(f"[{train['train_id']}] Speed: {speed}km/h--> API Response: {res.status_code}")

        step += 1
        time.sleep(2)

if __name__ == "__main__":
    run_simulation()