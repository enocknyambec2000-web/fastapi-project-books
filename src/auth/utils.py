from passlib.context import CryptContext
from datetime import timedelta, datetime
from src.config import config
import jwt
import uuid
import logging
from itsdangerous import URLSafeTimedSerializer

passwd_context = CryptContext(
    schemes=["pbkdf2_sha256"],
)

ACCESS_TOKEN_EXPIRY = 3600

def generate_passwd_hash(password: str) -> str:
    return passwd_context.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return passwd_context.verify(password, password_hash)


def create_access_token(user_data: dict, expiry: timedelta = None, refresh: bool= False):
    payload = {}
    
    payload['user'] = user_data
    payload['exp'] = datetime.now() + (expiry if expiry is not None else timedelta(seconds=ACCESS_TOKEN_EXPIRY))
    
    payload['jti'] = str(uuid.uuid4())
    
    payload['refresh'] = refresh
    
    token = jwt.encode(
        payload=payload,
        key=config.JWT_SECRET,
        algorithm=config.JWT_ALGORITHM
    )
    
    return token

def decode_token(token: str) -> dict:
    try:
        token_data = jwt.decode(
            jwt= token,
            key=config.JWT_SECRET,
            algorithms=[config.JWT_ALGORITHM]
        )
        
        return token_data
    
    except jwt.PyJWTError as e:
        logging.exception(e)
        return None 

serializer = URLSafeTimedSerializer(
    secret_key=config.JWT_SECRET, salt="email-verification"
)

def create_url_safe_token(data: dict):
    
    token = serializer.dumps(data)
    
    return token

def decode_url_safe_token(token:str):
    try:
        token_data = serializer.loads(token)
        
        return token_data
    
    except Exception as e:
        logging.error(str(e))