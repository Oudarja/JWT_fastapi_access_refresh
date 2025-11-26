import os
import uuid
from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import HTTPException, status
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.model.refresh_token_model import RefreshToken
from dotenv import load_dotenv


load_dotenv()

SECRET_KEY_ACCESS = os.getenv("SECRET_KEY_ACCESS")
SECRET_KEY_REFRESH=os.getenv("SECRET_KEY_REFRESH")

ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
REFRESH_TOKEN_EXPIRE_MINUETS=int(os.getenv("REFRESH_TOKEN_EXPIRE_MINUETS"))

# a Python library used for hashing passwords securely.
# CryptContext manages password hashing schemes and provides helper functions:
# hash(password) → create a hashed password
# verify(password, hashed) → check if a password matches a hash
# schemes indicates by which method hashing will be done 
# Handles old hashes that use deprecated algorithms.
# "auto" → PassLib will automatically handle migrating old hashes to the new scheme if needed.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

#  hashing Password 
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# verify password
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# CReating refresh token

'''
id → Auto-increment primary key. Automatically assigned by the database when a row is inserted.

revoked → Default value is False. If you don’t pass it when creating RefreshToken, SQLAlchemy uses the default.

created_at → Default value is datetime.utcnow. SQLAlchemy sets it automatically when inserting the row if you don’t
provide it.

'''

def create_refresh_token(db:Session,user_email:str):
    jti=str(uuid.uuid4())
    expire=datetime.utcnow()+timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUETS)

    # IN payload there is  
    # Subject (the user the token is issued for)
    # exp: Expiration datetime (when the token becomes invalid)
    # iat(Issued At): Issued At datetime (when the token was created)
    payload={
        'sub':user_email,
        'jti': jti,
        'exp': expire,
        'iat':datetime.utcnow()
    }

    refresh_token=jwt.encode(payload,SECRET_KEY_REFRESH,algorithm=ALGORITHM)

    db_token=RefreshToken(
        jti=jti,
        user_email=user_email,
        token=refresh_token,
        expires_at=expire
    )

    db.add(db_token)

    db.commit()

    # After db.commit(), SQLAlchemy reloads the object from the database.
    # This is important because fields like id (auto-increment) or default 
    # timestamps (created_at) are now populated in your Python object.

    db.refresh(db_token)
    return db_token



# Creating access Token 
def create_access_token(data: dict):
    """Create JWT token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow()
    })
    return jwt.encode(to_encode, SECRET_KEY_ACCESS, algorithm=ALGORITHM)


# db is your SQLAlchemy session (Session)

def verify_refresh_token(db:Session,token:str):

    '''
    decode and verify JWT token    
    '''
    try:
        payload=jwt.decode(token,SECRET_KEY_REFRESH,algorithms=ALGORITHM)
        jti=payload.get("jti")
        email=payload.get("sub")

        # .first() returns the first row from the query result.
        # searching in the database after decoding the refresh token
        db_token=db.query(RefreshToken).filter_by(jti=jti).first()

        if not db_token:
            raise HTTPException(status_code=401,detail='Refresh token not found')
        elif db_token.revoked:
            raise HTTPException(status_code=401,detail='Refresh token not found')
        elif db_token.expires_at<datetime.utcnow():
            raise HTTPException(status_code=401,detail='Refresh token expired')
        
        return (email,jti)

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refreshed token",
            headers={"WWW-Authenticate": "Bearer"},
        )




# verifying access token
def verify_token(token: str):
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token,SECRET_KEY_ACCESS, algorithms=[ALGORITHM])
        email= payload.get("sub")
        if email is None:
            raise JWTError("Token missing 'sub'")
        return email
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )



# Revoke old refresh token 
# "revoke" a refresh token means to officially cancel or invalidate its 
# power or effect, making it instantly unusable for obtaining new access tokens


def revoke_refresh_token(db:Session,jti:str):
    token_row= db.query(RefreshToken).filter_by(jti=jti).first()
    if token_row:
        token_row.revoked=True
        db.commit()

