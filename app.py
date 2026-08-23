from fastapi import FastAPI, Request, Response, HTTPException, Header, Depends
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


async def get_user(authorization: Optional[str] = Header(None)):
    if  not authorization:
        raise HTTPException(status_code=401, detail='Access token required')

    parts = authorization.split(' ')

    if len(parts) != 2 or parts[0] != 'Bearer' or not parts[1]:
        raise HTTPException(status_code=401, detail= 'Access Token Required')

    token = parts[1]

    try: 
        user_response = supabase.auth.get_user(token)
    except Exception as e:
        raise HTTPException(status_code=401, detail='Invalid or Expired token')

    user = user_response.user
    return user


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


#Added verification of tokens

@app.get('/public/info')
def publicinfo():
    return JSONResponse({'message': "Hello Stranger! This information is public"})

@app.get('/protected/profile')
async def get_profile(current_user = Depends(get_user)):
    return {'email': current_user.email, 'id' : current_user.id}

@app.post('/protected/logout')
async def logout(current_user = Depends(get_user)):
    try:
        supabase.auth.sign_out()
    except Exception as e:
        return HTTPException(status_code=401, detail = str(e))

    return Response(status_code=204)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)
