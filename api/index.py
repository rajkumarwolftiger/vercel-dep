# api/index.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import json
from io import StringIO

# --- FIXED: EMBED DATA DIRECTLY FOR VERCEL SERVERLESS RELIABILITY ---
# The contents of q-vercel-latency.json are embedded here as a string.
TELEMETRY_JSON = """
[
  {
    "region": "apac",
    "service": "checkout",
    "latency_ms": 184.74,
    "uptime_pct": 97.237,
    "timestamp": 20250301
  },
  {
    "region": "apac",
    "service": "analytics",
    "latency_ms": 105.59,
    "uptime_pct": 98.478,
    "timestamp": 20250302
  },
  {
    "region": "apac",
    "service": "support",
    "latency_ms": 224.13,
    "uptime_pct": 97.777,
    "timestamp": 20250303
  },
  {
    "region": "apac",
    "service": "catalog",
    "latency_ms": 144.59,
    "uptime_pct": 98.716,
    "timestamp": 20250304
  },
  {
    "region": "apac",
    "service": "analytics",
    "latency_ms": 175.05,
    "uptime_pct": 98.475,
    "timestamp": 20250305
  },
  {
    "region": "apac",
    "service": "analytics",
    "latency_ms": 217.97,
    "uptime_pct": 97.192,
    "timestamp": 20250306
  },
  {
    "region": "apac",
    "service": "payments",
    "latency_ms": 146.93,
    "uptime_pct": 97.565,
    "timestamp": 20250307
  },
  {
    "region": "apac",
    "service": "catalog",
    "latency_ms": 189.7,
    "uptime_pct": 98.226,
    "timestamp": 20250308
  },
  {
    "region": "apac",
    "service": "support",
    "latency_ms": 187.14,
    "uptime_pct": 99.266,
    "timestamp": 20250309
  },
  {
    "region": "apac",
    "service": "checkout",
    "latency_ms": 231.67,
    "uptime_pct": 99.102,
    "timestamp": 20250310
  },
  {
    "region": "apac",
    "service": "checkout",
    "latency_ms": 107.44,
    "uptime_pct": 98.524,
    "timestamp": 20250311
  },
  {
    "region": "apac",
    "service": "catalog",
    "latency_ms": 198.09,
    "uptime_pct": 98.185,
    "timestamp": 20250312
  },
  {
    "region": "emea",
    "service": "payments",
    "latency_ms": 107.8,
    "uptime_pct": 98.173,
    "timestamp": 20250301
  },
  {
    "region": "emea",
    "service": "recommendations",
    "latency_ms": 223.96,
    "uptime_pct": 97.623,
    "timestamp": 20250302
  },
  {
    "region": "emea",
    "service": "checkout",
    "latency_ms": 136.55,
    "uptime_pct": 99.249,
    "timestamp": 20250303
  },
  {
    "region": "emea",
    "service": "analytics",
    "latency_ms": 116.38,
    "uptime_pct": 98.413,
    "timestamp": 20250304
  },
  {
    "region": "emea",
    "service": "recommendations",
    "latency_ms": 153.59,
    "uptime_pct": 98.491,
    "timestamp": 20250305
  },
  {
    "region": "emea",
    "service": "checkout",
    "latency_ms": 160.04,
    "uptime_pct": 98.907,
    "timestamp": 20250306
  },
  {
    "region": "emea",
    "service": "payments",
    "latency_ms": 177.7,
    "uptime_pct": 98.03,
    "timestamp": 20250307
  },
  {
    "region": "emea",
    "service": "recommendations",
    "latency_ms": 138.01,
    "uptime_pct": 98.695,
    "timestamp": 20250308
  },
  {
    "region": "emea",
    "service": "recommendations",
    "latency_ms": 147.4,
    "uptime_pct": 98.487,
    "timestamp": 20250309
  },
  {
    "region": "emea",
    "service": "checkout",
    "latency_ms": 218.41,
    "uptime_pct": 98.775,
    "timestamp": 20250310
  },
  {
    "region": "emea",
    "service": "payments",
    "latency_ms": 193.85,
    "uptime_pct": 97.916,
    "timestamp": 20250311
  },
  {
    "region": "emea",
    "service": "checkout",
    "latency_ms": 122.8,
    "uptime_pct": 98.659,
    "timestamp": 20250312
  },
  {
    "region": "amer",
    "service": "catalog",
    "latency_ms": 223.9,
    "uptime_pct": 98.066,
    "timestamp": 20250301
  },
  {
    "region": "amer",
    "service": "catalog",
    "latency_ms": 134.28,
    "uptime_pct": 98.635,
    "timestamp": 20250302
  },
  {
    "region": "amer",
    "service": "support",
    "latency_ms": 134.54,
    "uptime_pct": 97.861,
    "timestamp": 20250303
  },
  {
    "region": "amer",
    "service": "recommendations",
    "latency_ms": 216.36,
    "uptime_pct": 98.921,
    "timestamp": 20250304
  },
  {
    "region": "amer",
    "service": "catalog",
    "latency_ms": 229.97,
    "uptime_pct": 98.041,
    "timestamp": 20250305
  },
  {
    "region": "amer",
    "service": "checkout",
    "latency_ms": 158.95,
    "uptime_pct": 98.465,
    "timestamp": 20250306
  },
  {
    "region": "amer",
    "service": "catalog",
    "latency_ms": 185.75,
    "uptime_pct": 97.837,
    "timestamp": 20250307
  },
  {
    "region": "amer",
    "service": "recommendations",
    "latency_ms": 122.52,
    "uptime_pct": 97.973,
    "timestamp": 20250308
  },
  {
    "region": "amer",
    "service": "support",
    "latency_ms": 157.45,
    "uptime_pct": 97.398,
    "timestamp": 20250309
  },
  {
    "region": "amer",
    "service": "analytics",
    "latency_ms": 221.51,
    "uptime_pct": 98.138,
    "timestamp": 20250310
  },
  {
    "region": "amer",
    "service": "catalog",
    "latency_ms": 148.8,
    "uptime_pct": 97.838,
    "timestamp": 20250311
  },
  {
    "region": "amer",
    "service": "payments",
    "latency_ms": 135.76,
    "uptime_pct": 99.429,
    "timestamp": 20250312
  }
]
"""

# Load the data once into the DataFrame using StringIO
df = pd.read_json(StringIO(TELEMETRY_JSON))
# ----------------------------------------------------------------------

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
    # Data is guaranteed to be loaded from the string, so this check is simpler
    if df.empty:
        # This should ideally never happen with the embedded data
        return JSONResponse(status_code=500, content={"error": "Telemetry data failed to load."})

    try:
        data = await request.json()
    except json.JSONDecodeError:
        return JSONResponse(status_code=400, content={"error": "Invalid JSON body"})

    regions_filter = data.get("regions", [])
    threshold_ms = data.get("threshold_ms", 0)

    # Filter by requested regions
    filtered_df = df[df['region'].isin(regions_filter)]
    
    # Check if filtering resulted in an empty DataFrame
    if filtered_df.empty:
         return JSONResponse(status_code=404, content={"message": "No data found for the specified regions."})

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
