from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    class Config:
        model_config = ConfigDict(from_attributes=True)


class AccountBase(BaseModel):
    bank_name: str
    account_number: str
    initial_balance: float

class AccountCreate(AccountBase):
    pass

class AccountUpdate(AccountBase):
    pass

# NEW (Partial Update)
class AccountPatch(BaseModel):
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    initial_balance: Optional[float] = None


class AccountResponse(AccountBase):
    current_balance: float
    id: int

    class Config:
        model_config = ConfigDict(from_attributes=True)
