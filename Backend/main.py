from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from analytics import router as analytics_router

import models
import schemas
import auth
from database import engine, get_db
from dependencies import get_current_user
from models import User, HabitEntry

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Habit Tracker API")

app.include_router(analytics_router)

@app.post("/signup", response_model=schemas.UserResponse, status_code=201)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(
        (User.email == user.email) | (User.username == user.username)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email or username already taken")
    
    hashed_pw = auth.get_password_hash(user.password)
    new_user = User(email=user.email, username=user.username, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/token", response_model=schemas.Token)
def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or not auth.verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/habits", response_model=schemas.HabitEntryResponse, status_code=201)
def create_habit(
    entry: schemas.HabitEntryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing = db.query(HabitEntry).filter(
        HabitEntry.user_id == current_user.id,
        HabitEntry.date == entry.date
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Entry for this date already exists")
    
    db_entry = HabitEntry(
        user_id=current_user.id,
        date=entry.date,
        study_hours=entry.study_hours,
        sleep_hours=entry.sleep_hours,
        screen_time_hours=entry.screen_time_hours
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry

@app.get("/habits", response_model=List[schemas.HabitEntryResponse])
def get_my_habits(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    entries = db.query(HabitEntry).filter(
        HabitEntry.user_id == current_user.id
    ).order_by(HabitEntry.date.desc()).all()
    return entries

@app.get("/")
def root():
    return {"message": "Habit Tracker API is running"}