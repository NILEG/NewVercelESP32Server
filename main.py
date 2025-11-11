import firebase_admin
from firebase_admin import credentials, db
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import os  
import json 

try:
    firebase_creds_json = os.environ.get('FIREBASE_CREDS_JSON')
    firebase_db_url = os.environ.get('FIREBASE_DB_URL')

    if not firebase_creds_json:
        raise ValueError("FIREBASE_CREDS_JSON environment variable not set.")
    if not firebase_db_url:
        raise ValueError("FIREBASE_DB_URL environment variable not set.")

    # Convert the JSON string back into a dictionary
    cred_dict = json.loads(firebase_creds_json)
    
    cred = credentials.Certificate(cred_dict)

    firebase_admin.initialize_app(cred, {
        'databaseURL': firebase_db_url
    })

except ValueError as e:
    print(f"Error initializing Firebase: {e}")
    # Handle the case where env vars aren't set (e.g., during Vercel build)
    # The app will still build, but will fail at runtime if not configured.
except json.JSONDecodeError:
    print("Error: FIREBASE_CREDS_JSON is not valid JSON.")
except Exception as e:
    print(f"An unexpected error occurred during Firebase init: {e}")


app = FastAPI()

class GSRData(BaseModel):
    gsr_ohms: int

@app.get("/") # Add a root endpoint for testing
async def read_root():
    return {"status": "API is running"}

@app.post("/log_data")
async def log_gsr_data(data: GSRData):
    try:
        ref = db.reference('gsr_logs')
        
        timestamp_str = datetime.utcnow().isoformat()

        ref.push().set({
            'resistance_ohms': data.gsr_ohms,
            'timestamp': timestamp_str  
        })
        
        print(f"Logged data: {data.gsr_ohms} ohms at {timestamp_str}")
        return {"status": "success", "data_logged": data.dict()}
    except Exception as e:
        print(f"Error logging data: {e}")
        return {"status": "error", "message": str(e)}