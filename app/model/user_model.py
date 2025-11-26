from app.database.db import Base

from datetime import datetime

from sqlalchemy import Column,String, Integer,DateTime,Boolean,ForeignKey

from sqlalchemy.orm import relationship



# This is sql model for RefreshToken

class User_Model(Base):
    __tablename__="User"
    id=Column(Integer,primary_key=True,index=True)
    user_name=Column(String(255))
    email=Column(String(255),index=True)
    password=Column(String(255),index=True)
    is_student = Column(Boolean, default=False)
    mobile_number = Column(String(20), nullable=True)
    age=Column(String(5),nullable=False)



