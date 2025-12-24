from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from apps.db import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    accounts = relationship("Account", back_populates="user", cascade="all, delete")


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    # ⬇️ User ForeignKey
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    bank_name = Column(String, index=True)
    account_number = Column(String, unique=True, index=True)
    initial_balance = Column(Float, default=0.0)
    current_balance = Column(Float, default=0.0)

    # Relationship: many accounts → one user
    user = relationship("User", back_populates="accounts")
