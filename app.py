from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import os
from supabase import create_client, Client

load_dotenv()

SB_URL = os.getenv("SUPABASE_URL")
SB_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SB_URL, SB_KEY)

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    print("Connected to Supabase")

if __name__ == "__main__":
    import uvicorn