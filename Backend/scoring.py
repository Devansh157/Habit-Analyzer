from datetime import date, timedelta
import pandas as pd
from typing import List, Dict

def calculate_daily_score(study: float, sleep: float, screen: float) -> float:
    """
    A simple scoring system (0-100):
    - Study: 0-8 hours, max 40 points (5 points per hour)
    - Sleep: 6-9 hours ideal, max 30 points (10 points penalty per hour outside range)
    - Screen: 0-6 hours ideal, max 30 points (5 points penalty per hour above 6)
    """
    score = 0.0
    
    # Study score (max 40)
    study_score = min(study * 5, 40)
    score += study_score
    
    # Sleep score (max 30, ideal 6-9 hours)
    if sleep < 6:
        sleep_score = max(0, 30 - (6 - sleep) * 10)
    elif sleep > 9:
        sleep_score = max(0, 30 - (sleep - 9) * 10)
    else:
        sleep_score = 30
    score += sleep_score
    
    # Screen score (max 30, ideal <=6 hours)
    if screen <= 6:
        screen_score = 30
    else:
        screen_score = max(0, 30 - (screen - 6) * 5)
    score += screen_score
    
    return round(score, 1)

def calculate_streak(df: pd.DataFrame) -> Dict:
    """
    Detects streak of days where:
    - study >= 2 hours
    - sleep >= 6 hours
    - screen_time <= 6 hours
    """
    if df.empty:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "streak_days": [],
            "streak_goal": "study ≥ 2h, sleep ≥ 6h, screen ≤ 6h"
        }
    
    # Ensure sorted by date
    df = df.sort_values("date").reset_index(drop=True)
    
    # Create boolean column for "good day"
    df["is_good_day"] = (
        (df["study_hours"] >= 2) &
        (df["sleep_hours"] >= 6) &
        (df["screen_time_hours"] <= 6)
    )
    
    # Calculate streaks
    current_streak = 0
    longest_streak = 0
    streak_days = []
    temp_streak = []
    
    for i, row in df.iterrows():
        if row["is_good_day"]:
            temp_streak.append(row["date"])
        else:
            if len(temp_streak) > longest_streak:
                longest_streak = len(temp_streak)
                streak_days = temp_streak.copy()
            temp_streak = []
    
    # Check final streak
    if len(temp_streak) > 0:
        if len(temp_streak) > longest_streak:
            longest_streak = len(temp_streak)
            streak_days = temp_streak.copy()
        current_streak = len(temp_streak)
    else:
        current_streak = 0
    
    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "streak_days": streak_days,
        "streak_goal": "study ≥ 2 hours, sleep ≥ 6 hours, screen ≤ 6 hours"
    }