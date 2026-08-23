from fastapi import FastAPI, Request, Response, HTTPException, Header
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import os
from pydantic import BaseModel
from supabase import create_client, Client
from contextlib import asynccontextmanager
from typing import Optional

load_dotenv()

SB_URL = os.getenv("SUPABASE_URL")
SB_KEY = os.getenv("SUPABASE_KEY")
print(SB_KEY, os.getenv("SUPABASE_URL"))
supabase: Client = create_client(SB_URL, SB_KEY)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Connected to Supabase")
    yield
    print("Shutting down")

app = FastAPI(lifespan=lifespan)

class LoginRequest(BaseModel):
    email:str
    password:str


@app.post('/auth/signup')
async def signup(data:LoginRequest):
    try:
        response = supabase.auth.sign_up({
            "email":data.email,
            "password":data.password,
        })
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


    return JSONResponse({
        'email': data.email,
        'password': data.password
        }, status_code=200)

@app.post('/auth/login')
async def login(data:LoginRequest):
    try:
        response = supabase.auth.sign_in_with_password({
            'email':data.email,
            'password':data.password
        })
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

    return {
        'user': response.user,
        'access_token': response.session.access_token,
        'refresh_token': response.session.refresh_token,
    }

@app.get('/public/info')
def publicinfo():
    return JSONResponse({'message': "Hello Stranger! This information is public"})

@app.get('/protected/profile')
async def get_profile(authorization: Optional[str] = Header(None)):
    if not authorization:
        return JSONResponse(status_code=401, content={"error": "Access token required"})

    parts = authorization.split(" ")
    if len(parts) != 2 or parts[0] != "Bearer" or not parts[1]:
        return JSONResponse(status_code=401, content={"error": "Access token required"})

    token = parts[1]

    # TODO: verify token with Supabase in a later step
    return {"message": "Token received", "token": token}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)
