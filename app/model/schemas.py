from pydantic import BaseModel
from typing import Optional


class UserBase(BaseModel):
    name: str
    email: str
    password: str
    # Optional[X] means the value can be of type X or None.
    # Essentially: the field is not required; it can be omitted 
    # in requests or responses.
    is_student: Optional[bool] = False
    mobile_number: Optional[str] = None
    age: str
    

