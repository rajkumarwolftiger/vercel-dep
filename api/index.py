# api/index.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import json
from pathlib import Path

# --- File Loading Code ---
# Find the directory where this script is located
script_dir = Path(__file__).resolve().parent
data_file_path = script_dir / "q-vercel-latency.json"

try:
    # Attempt to read the JSON file relative to the script
    df = pd.read_json(data_file_path)
except FileNotFoundError:
    # If the file is not found (common Vercel issue), you would typically
    # fall back to a safer method or fail the deployment.
    # For this exercise, we'll return an error if the file isn't accessible.
    print(f"ERROR: Data file not found at {data_file_path}")
    df = pd.DataFrame() # Create an empty DataFrame to prevent crash

app = FastAPI()

# Enable CORS for all origins and POST methods
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

@app.post("/metrics")
async def get_metrics(request: Request):
    if df.empty:
        return JSONResponse(status_code=500, content={"error": "Telemetry data failed to load."})

    try:
        data = await request.json()
    except json.JSONDecodeError:
        return JSONResponse(status_code=400, content={"error": "Invalid JSON body"})
        
    regions_filter = data.get("regions", [])
    threshold_ms = data.get("threshold_ms", 0)

    # Filter by requested regions
    filtered_df = df[df['region'].isin(regions_filter)]
    
    # ... rest of the metric calculation logic remains the same ...
    results = []
    
    for region, group in filtered_df.groupby('region'):
        # Calculate mean latency
        avg_latency = group['latency_ms'].mean()
        
        # Calculate 95th percentile latency
        p95_latency = np.percentile(group['latency_ms'], 95)
        
        # Calculate average uptime
        avg_uptime = group['uptime'].mean()
        
        # Calculate breaches (count of records above threshold)
        breaches = group[group['latency_ms'] > threshold_ms].shape[0]
        
        results.append({
            "region": region,
            "avg_latency": round(avg_latency, 2),
            "p95_latency": round(p95_latency, 2),
            "avg_uptime": round(avg_uptime, 2),
            "breaches": breaches
        })

    return results

# Optional: Add a health check route
@app.get("/")
def health_check():
    return {"status": "ok", "message": "Analytics endpoint is running."}
