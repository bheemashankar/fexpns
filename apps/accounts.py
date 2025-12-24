from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from apps import db, schemas
from apps.auth import login_required
from apps.models import User, Account

router = APIRouter(
    prefix='/api/v1.0',
    tags=["Accounts"],
    dependencies=[Depends(login_required)]
)

# Dependency to get DB session
def get_db():
    database = db.SessionLocal()
    try:
        yield database
    finally:
        database.close()

# ------------------------------------------
#                CRUD APIs
# ------------------------------------------

# Create Account
@router.post("/accounts", response_model=schemas.AccountResponse)
def create_account(
        account: schemas.AccountCreate,
        database: Session = Depends(get_db),
        current_user: str = Depends(login_required)
    ):
    user = database.query(User).filter(User.username == current_user).first()
    user_id: int = user.id

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db_account = Account(
        user_id=user_id,
        bank_name=account.bank_name,
        account_number=account.account_number,
        initial_balance=account.initial_balance,
        current_balance=account.initial_balance,
    )

    database.add(db_account)
    database.commit()
    database.refresh(db_account)
    return db_account


# List All Accounts
@router.get("/accounts", response_model=List[schemas.AccountResponse])
def list_accounts(
        database: Session = Depends(get_db),
        current_user: str = Depends(login_required)
    ):
    user = database.query(User).filter(User.username == current_user).first()
    user_id: int = user.id

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return database.query(Account).filter(Account.user_id == user_id).all()


# Get Single Account
@router.get("/accounts/{account_id}", response_model=schemas.AccountResponse)
def get_account(
        account_id: int,
        database: Session = Depends(get_db),
        current_user: str = Depends(login_required)
    ):
    user = database.query(User).filter(User.username == current_user).first()
    user_id: int = user.id

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    account = database.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return account


# Update Account
@router.put("/accounts/{account_id}", response_model=schemas.AccountResponse)
def update_account(
        account_id: int,
        updated: schemas.AccountUpdate,
        database: Session = Depends(get_db),
        current_user: str = Depends(login_required)
    ):
    user = database.query(User).filter(User.username == current_user).first()
    user_id: int = user.id

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    account = database.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Check if initial_balance is being changed
    if updated.initial_balance != account.initial_balance:
        diff = updated.initial_balance - account.initial_balance
        account.current_balance += diff  # adjust current balance

    for key, value in updated.dict().items():
        setattr(account, key, value)

    database.commit()
    database.refresh(account)

    return account

# -------------------------------
#        PATCH (Partial Update)
# -------------------------------
@router.patch("/accounts/{account_id}", response_model=schemas.AccountResponse)
def patch_account(
        account_id: int,
        updated: schemas.AccountPatch,
        database: Session = Depends(get_db),
        current_user: str = Depends(login_required)
    ):
    user = database.query(User).filter(User.username == current_user).first()
    user_id: int = user.id

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    account = database.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    patch_data = updated.dict(exclude_unset=True)

    # Detect if initial_balance is modified
    if "initial_balance" in patch_data:
        new_initial = patch_data["initial_balance"]
        old_initial = account.initial_balance
        diff = new_initial - old_initial

        # Adjust current balance
        account.current_balance += diff

        # Now actually update initial balance
        account.initial_balance = new_initial

        # Remove from patch_data so it's not applied twice
        del patch_data["initial_balance"]

    # Apply remaining fields normally
    for key, value in patch_data.items():
        setattr(account, key, value)

    database.commit()
    database.refresh(account)

    return account


# Delete Account
@router.delete("/accounts/{account_id}")
def delete_account(
        account_id: int,
        database: Session = Depends(get_db),
        current_user: str = Depends(login_required)
    ):
    user = database.query(User).filter(User.username == current_user).first()
    user_id: int = user.id

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    account = database.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    database.delete(account)
    database.commit()

    return {"message": "Account deleted successfully"}
