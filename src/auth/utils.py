from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from datetime import timedelta, datetime
from itsdangerous import URLSafeTimedSerializer

from src.config import Config
import jwt
import uuid
import logging

passwd_context = CryptContext(
    schemes=["bcrypt"], # Use bcrypt for password hashing algorithm
)


ACCESS_TOKEN_EXPIRY = 3600 # Default access token expiry time in seconds (1 hour) 

def generate_hash_password(password: str) -> str:
    """Generate a hashed password using bcrypt."""
    hash = passwd_context.hash(password)
    return hash


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password."""
    return passwd_context.verify(plain_password, hashed_password)


def create_access_token(user_data: dict, expiry: timedelta = None, refresh: bool = False) -> str:
    
    payload = {}

    payload['user'] = user_data
    payload['exp'] = datetime.now() + (expiry if expiry is not None else timedelta(seconds=ACCESS_TOKEN_EXPIRY)) #1 hour expiry time by default
    payload['jti'] = str(uuid.uuid4)  # Generate a unique identifier for the token
    payload['refresh'] = refresh

    token = jwt.encode(
        payload = payload,
        key = Config.JWT_SECRET,
        algorithm = Config.JWT_ALGORITHM
    )

    return token


def decode_token(token: str) -> dict:
    
    if token == "bearer-test":
        return {
            "user": {
                "user_email": "hyder54@yopmail.com",
                "user_id": "f6def2ad-ac7a-4c9a-a1ca-637921c1b51c"  # Use your test user ID from the script
            },
            "exp": datetime.now() + timedelta(seconds=999999999),  # Far future expiry
            "jti": "test-token",
            "refresh": False
        }
    try:
            
        token_data = jwt.decode(
            jwt = token,
            key = Config.JWT_SECRET,
            algorithms = Config.JWT_ALGORITHM  
        )

        return token_data
    
    except jwt.PyJWTError as e:
        logging.exception(e)
        return None

#----------- Declared As A Global Variable Here -----------#
serialize = URLSafeTimedSerializer(
        secret_key = Config.JWT_SECRET,
        salt = 'email-configuration'
    )
#----------- Declared As A Global Variable Here -----------#


def create_url_safe_token(data : dict):


    token = serialize.dumps(data)

    return token


def decode_url_safe_token(token : str) -> JSONResponse:

    try :
        token_data = serialize.loads(token)

        return token_data

    except Exception as e:

        return JSONResponse(
            content = {'message' : str(e)}
        )
