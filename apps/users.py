from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from apps import db, models, schemas, auth
from apps.auth import SECRET_KEY, ALGORITHM, api_key_header, get_current_user


router = APIRouter(tags=["Users"])

# Dependency to get DB session
def get_db():
    database = db.SessionLocal()
    try:
        yield database
    finally:
        database.close()

@router.post("/signup", response_model=schemas.UserResponse)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_pw = auth.get_password_hash(user.password)
    new_user = models.User(username=user.username, email=user.email, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/token")
def login(user: schemas.UserLogin, database: Session = Depends(get_db)):
    db_user = database.query(models.User).filter(models.User.username == user.username).first()
    if not db_user or not auth.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = auth.create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/checktoken")
def validate_token(info: dict = Depends(get_current_user)):
    """
    Validate the provided JWT access token.
    Returns token status, expiration, and payload data if valid.
    """
    try:
        username = info.get("sub")
        exp = info.get("exp")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        # Check token expiration safely (timezone-aware)
        if datetime.fromtimestamp(exp, tz=timezone.utc) < datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="Token expired")

        dt = datetime.fromtimestamp(exp) if exp else None
        # Token is valid
        return {
            "valid": True,
            "username": username,
            "expires_at": dt.isoformat() if dt else None,
            "message": "Token is valid"
        }

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
