from app.database.db import Base

from datetime import datetime

from sqlalchemy import Column,String, Integer,DateTime,Boolean,ForeignKey

from sqlalchemy.orm import relationship



# This is sql model for RefreshToken

class RefreshToken(Base):
    __tablename__="refresh_token"
    id=Column(Integer,primary_key=True,index=True)
    # Jti is JWT id (Json web token id) 
    jti=Column(String(255),unique=True,index=True)
    user_email=Column(String(255),index=True)
    token=Column(String(255))
    expires_at=Column(DateTime)
    revoked=Column(Boolean,default=False)
    created_at=Column(DateTime,default=datetime.utcnow())

    








