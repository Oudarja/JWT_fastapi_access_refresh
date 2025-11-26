from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.model.schemas import UserBase
from sqlalchemy.orm import Session
from app.dependencies.db_depends import get_db 
from app.services.auth_services import (
    create_access_token,
    create_refresh_token,
    verify_token,
    verify_refresh_token,
    hash_password,
    verify_password,
    revoke_refresh_token
)
from app.model.user_model import User_Model

from app.dependencies.auth_depends import oauth2_scheme

router = APIRouter()

# In-memory fake database
# fake_users_db = {}

# tokens optional, but often sent to auto-login the user.
@router.post("/signup")
def signup(user: UserBase,db:Session=Depends(get_db)):

    existing_user = db.query(User_Model).filter(User_Model.email == user.email).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pwd = hash_password(user.password)

    # create a new user object

    new_user=User_Model(
        user_name=user.name,
        email=user.email,
        password=hashed_pwd,
        is_student=user.is_student,
        mobile_number=user.mobile_number,
        age=user.age
        
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    access_token = create_access_token({"sub": user.email})
    refresh_token=create_refresh_token(db,user.email)
    return {
        "user": user.email,  
        "access_token": access_token,
        "refresh_token":refresh_token
    }


# Login (OAuth2PasswordRequestForm)
# In case of login refresh and access token generated from server and sent to the client 
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):
    """
    OAuth2PasswordRequestForm provides form fields:
    - username
    - password
    """
    user = db.query(User_Model).filter(form_data.username==User_Model.email).first()



    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token= create_access_token({"sub": user.email})
    refresh_token= create_refresh_token(db,user.email)

    # username is email
    return {
        "user": user.email,  
        "access_token": access_token,
        "refresh_token":refresh_token
    }


# refreshing of access token if it is expired

@router.post("/refresh")
def refresh_access_token(refresh_token:str,db:Session=Depends(get_db)):
    email,jti=verify_refresh_token(db,refresh_token)

    # making revoked True means it has been revoked 
    # BY default it is false
    revoke_refresh_token(db,jti)
    # passing a dictionary {"sub":email}
    new_access=create_access_token({"sub":email})
    new_refresh=create_refresh_token(db,email)

    return {
        "access_token":new_access,
        "refresh_token":new_refresh
    }


#  Profile (Protected Route)
@router.get("/profile")
def get_profile(token: str = Depends(oauth2_scheme),db:Session=Depends(get_db)):
    """Get the profile of the authenticated user."""
    email = verify_token(token)
    user=db.query(User_Model).filter(User_Model.email==email).first()
    # user = fake_users_db.get(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"name": user.user_name, "email": user.email}