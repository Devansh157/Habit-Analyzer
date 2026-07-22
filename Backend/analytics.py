from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, timedelta
from typing import List, Dict, Optional
from pydantic import BaseModel
import pandas as pd
from scoring import calculate_daily_score, calculate_streak
from datetime import date, timedelta


from database import get_db
from dependencies import get_current_user
from models import User, HabitEntry
from scoring import calculate_daily_score, calculate_streak

router = APIRouter(prefix="/analytics", tags=["analytics"])

# ---------- Response Models ----------

class InsightItem(BaseModel):
    icon: str
    message: str
    color: str  # e.g., "success", "warning", "danger", "info"


class PredictionResponse(BaseModel):
    productivity: str  # "High", "Medium", "Low"
    risk: str          # "Distraction", "Burnout", "Fatigue", "None"
    advice: str
    confidence: int    # 0-100


class SummaryResponse(BaseModel):
    total_days: int
    avg_study: float
    avg_sleep: float
    avg_screen: float
    avg_score: float
    best_day: Optional[Dict] = None
    worst_day: Optional[Dict] = None


class TrendDataPoint(BaseModel):
    date: date
    study_hours: Optional[float] = 0
    sleep_hours: Optional[float] = 0
    screen_time_hours: Optional[float] = 0

class StreakResponse(BaseModel):
    current_streak: int
    longest_streak: int
    streak_days: List[date]
    streak_goal: str  # e.g., "study > 2 hours AND sleep > 6 hours"

class CorrelationResponse(BaseModel):
    study_vs_sleep: float
    study_vs_screen: float
    sleep_vs_screen: float

class AnomalyResponse(BaseModel):
    date: date
    study_hours: Optional[float]
    sleep_hours: Optional[float]
    screen_time_hours: Optional[float]
    anomaly_score: float
    reason: str

# ---------- Helper: Get user's habit dataframe ----------
def get_habits_df(db: Session, user_id: int) -> pd.DataFrame:
    entries = db.query(HabitEntry).filter(
        HabitEntry.user_id == user_id
    ).order_by(HabitEntry.date).all()
    
    if not entries:
        return pd.DataFrame()
    
    data = [{
        "date": e.date,
        "study_hours": e.study_hours or 0,
        "sleep_hours": e.sleep_hours or 0,
        "screen_time_hours": e.screen_time_hours or 0,
    } for e in entries]
    
    df = pd.DataFrame(data)
    df["score"] = df.apply(lambda row: calculate_daily_score(
        row["study_hours"], row["sleep_hours"], row["screen_time_hours"]
    ), axis=1)
    return df

# ---------- 1. Summary / Averages ----------
@router.get("/summary", response_model=SummaryResponse)
def get_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    df = get_habits_df(db, current_user.id)
    if df.empty:
        raise HTTPException(status_code=404, detail="No habit data found")
    
    total_days = len(df)
    avg_study = df["study_hours"].mean()
    avg_sleep = df["sleep_hours"].mean()
    avg_screen = df["screen_time_hours"].mean()
    avg_score = df["score"].mean()
    
    best_idx = df["score"].idxmax()
    worst_idx = df["score"].idxmin()
    
    best_day = {
        "date": df.loc[best_idx, "date"].isoformat(),
        "study_hours": df.loc[best_idx, "study_hours"],
        "sleep_hours": df.loc[best_idx, "sleep_hours"],
        "screen_time_hours": df.loc[best_idx, "screen_time_hours"],
        "score": df.loc[best_idx, "score"]
    }
    
    worst_day = {
        "date": df.loc[worst_idx, "date"].isoformat(),
        "study_hours": df.loc[worst_idx, "study_hours"],
        "sleep_hours": df.loc[worst_idx, "sleep_hours"],
        "screen_time_hours": df.loc[worst_idx, "screen_time_hours"],
        "score": df.loc[worst_idx, "score"]
    }
    
    return {
        "total_days": total_days,
        "avg_study": round(avg_study, 2),
        "avg_sleep": round(avg_sleep, 2),
        "avg_screen": round(avg_screen, 2),
        "avg_score": round(avg_score, 2),
        "best_day": best_day,
        "worst_day": worst_day
    }

# ---------- 2. Streaks ----------
@router.get("/streaks", response_model=StreakResponse)
def get_streaks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    df = get_habits_df(db, current_user.id)
    if df.empty:
        raise HTTPException(status_code=404, detail="No habit data found")
    
    # Define streak condition: study >= 2 AND sleep >= 6 AND screen <= 6
    streak_info = calculate_streak(df)
    return streak_info

# ---------- 3. Correlations ----------
@router.get("/correlations", response_model=CorrelationResponse)
def get_correlations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    df = get_habits_df(db, current_user.id)
    if len(df) < 3:
        raise HTTPException(status_code=400, detail="Need at least 3 days of data for correlations")
    
    corr = df[["study_hours", "sleep_hours", "screen_time_hours"]].corr()
    
    return {
        "study_vs_sleep": round(corr.loc["study_hours", "sleep_hours"], 3),
        "study_vs_screen": round(corr.loc["study_hours", "screen_time_hours"], 3),
        "sleep_vs_screen": round(corr.loc["sleep_hours", "screen_time_hours"], 3)
    }

# ---------- 4. Anomaly Detection (Simple Z-Score) ----------
@router.get("/anomalies", response_model=List[AnomalyResponse])
def get_anomalies(
    threshold: float = 2.0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    df = get_habits_df(db, current_user.id)
    if len(df) < 5:
        raise HTTPException(status_code=400, detail="Need at least 5 days for anomaly detection")
    
    anomalies = []
    for col in ["study_hours", "sleep_hours", "screen_time_hours"]:
        mean = df[col].mean()
        std = df[col].std()
        if std == 0:
            continue
        df[f"{col}_zscore"] = (df[col] - mean) / std
    
    for idx, row in df.iterrows():
        max_z = max(
            abs(row.get("study_hours_zscore", 0)),
            abs(row.get("sleep_hours_zscore", 0)),
            abs(row.get("screen_time_hours_zscore", 0))
        )
        if max_z > threshold:
            # Find which metric caused the anomaly
            reasons = []
            if abs(row.get("study_hours_zscore", 0)) > threshold:
                reasons.append("study hours")
            if abs(row.get("sleep_hours_zscore", 0)) > threshold:
                reasons.append("sleep hours")
            if abs(row.get("screen_time_hours_zscore", 0)) > threshold:
                reasons.append("screen time")
            
            anomalies.append({
                "date": row["date"],
                "study_hours": row["study_hours"],
                "sleep_hours": row["sleep_hours"],
                "screen_time_hours": row["screen_time_hours"],
                "anomaly_score": round(max_z, 2),
                "reason": f"Unusual {', '.join(reasons)}"
            })
    
    return anomalies


@router.get("/trends", response_model=List[TrendDataPoint])
def get_trends(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Return last N days of habit data for trend charts."""
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    
    entries = db.query(HabitEntry).filter(
        HabitEntry.user_id == current_user.id,
        HabitEntry.date >= start_date,
        HabitEntry.date <= end_date
    ).order_by(HabitEntry.date).all()
    
    # Fill missing days with zeros
    result = []
    current = start_date
    entry_dict = {e.date: e for e in entries}
    
    while current <= end_date:
        if current in entry_dict:
            e = entry_dict[current]
            result.append({
                "date": current,
                "study_hours": e.study_hours or 0,
                "sleep_hours": e.sleep_hours or 0,
                "screen_time_hours": e.screen_time_hours or 0
            })
        else:
            result.append({
                "date": current,
                "study_hours": 0,
                "sleep_hours": 0,
                "screen_time_hours": 0
            })
        current += timedelta(days=1)
    
    return result


def compute_study_trend(db: Session, user_id: int) -> Optional[Dict]:
    today = date.today()
    last_week_start = today - timedelta(days=13)
    last_week_end = today - timedelta(days=7)
    this_week_start = today - timedelta(days=6)
    this_week_end = today
    
    entries = db.query(HabitEntry).filter(
        HabitEntry.user_id == user_id,
        HabitEntry.date >= last_week_start,
        HabitEntry.date <= this_week_end
    ).all()
    
    if len(entries) < 3:
        return None
    
    # Group by week
    last_week = [e for e in entries if last_week_start <= e.date <= last_week_end]
    this_week = [e for e in entries if this_week_start <= e.date <= this_week_end]
    
    if not last_week or not this_week:
        return None
    
    last_avg = sum(e.study_hours or 0 for e in last_week) / len(last_week)
    this_avg = sum(e.study_hours or 0 for e in this_week) / len(this_week)
    
    if last_avg == 0:
        return None
    
    change_pct = ((this_avg - last_avg) / last_avg) * 100
    return {
        "change_pct": round(change_pct, 1),
        "this_avg": round(this_avg, 1),
        "last_avg": round(last_avg, 1)
    }

@router.get("/insights", response_model=List[InsightItem])
def get_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    insights = []
    
    # 1. Study Trend (week over week)
    trend = compute_study_trend(db, current_user.id)
    if trend:
        change = trend["change_pct"]
        if change < -5:
            insights.append(InsightItem(
                icon="📉",
                message=f"Study dropped {abs(change)}% this week (avg {trend['this_avg']}h vs {trend['last_avg']}h)",
                color="danger"
            ))
        elif change > 10:
            insights.append(InsightItem(
                icon="📈",
                message=f"Study up {change}% this week! Keep it up!",
                color="success"
            ))
        else:
            insights.append(InsightItem(
                icon="📊",
                message=f"Study holding steady (avg {trend['this_avg']}h/day)",
                color="info"
            ))
    
    # 2. Sleep Deficit Detection
    # Get last 7 days average sleep
    week_ago = date.today() - timedelta(days=6)
    recent_entries = db.query(HabitEntry).filter(
        HabitEntry.user_id == current_user.id,
        HabitEntry.date >= week_ago
    ).all()
    
    if recent_entries:
        avg_sleep = sum(e.sleep_hours or 0 for e in recent_entries) / len(recent_entries)
        if avg_sleep < 6:
            insights.append(InsightItem(
                icon="⚠️",
                message=f"Sleep deficit detected: averaging only {avg_sleep:.1f}h/night (recommended 7-9h)",
                color="warning"
            ))
        elif avg_sleep > 9:
            insights.append(InsightItem(
                icon="😴",
                message=f"Oversleeping: averaging {avg_sleep:.1f}h/night (recommended 7-9h)",
                color="warning"
            ))
    
    # 3. Streak Status
    df = get_habits_df(db, current_user.id)
    if not df.empty:
        streak_info = calculate_streak(df)
        current = streak_info["current_streak"]
        if current >= 3:
            insights.append(InsightItem(
                icon="🔥",
                message=f"{current}-day streak maintained! Keep the momentum.",
                color="success"
            ))
        elif current > 0:
            insights.append(InsightItem(
                icon="🌱",
                message=f"{current}-day streak started. One more day to build the habit.",
                color="info"
            ))
        elif streak_info["longest_streak"] > 0:
            insights.append(InsightItem(
                icon="💪",
                message=f"Streak broken, but you've reached {streak_info['longest_streak']} days before. You can do it again!",
                color="warning"
            ))
    
    # 4. Screen Time Alert
    if recent_entries:
        avg_screen = sum(e.screen_time_hours or 0 for e in recent_entries) / len(recent_entries)
        if avg_screen > 6:
            insights.append(InsightItem(
                icon="📱",
                message=f"High screen time: averaging {avg_screen:.1f}h/day. Try to reduce.",
                color="warning"
            ))
    
    return insights


@router.get("/prediction", response_model=PredictionResponse)
def get_tomorrow_prediction(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get last 7 days of data
    end_date = date.today()
    start_date = end_date - timedelta(days=6)
    
    entries = db.query(HabitEntry).filter(
        HabitEntry.user_id == current_user.id,
        HabitEntry.date >= start_date,
        HabitEntry.date <= end_date
    ).order_by(HabitEntry.date.desc()).all()
    
    if len(entries) < 3:
        return PredictionResponse(
            productivity="Medium",
            risk="None",
            advice="Log at least 3 days of habits for accurate predictions.",
            confidence=30
        )
    
    # Calculate recent averages
    recent = entries[:3]  # last 3 days weighted more
    all_avg_study = sum(e.study_hours or 0 for e in entries) / len(entries)
    all_avg_sleep = sum(e.sleep_hours or 0 for e in entries) / len(entries)
    all_avg_screen = sum(e.screen_time_hours or 0 for e in entries) / len(entries)
    
    recent_study = sum(e.study_hours or 0 for e in recent) / len(recent)
    recent_sleep = sum(e.sleep_hours or 0 for e in recent) / len(recent)
    recent_screen = sum(e.screen_time_hours or 0 for e in recent) / len(recent)
    
    # Determine productivity level
    if recent_study >= 4 and recent_sleep >= 7 and recent_screen <= 5:
        productivity = "High"
    elif recent_study >= 2 and recent_sleep >= 6:
        productivity = "Medium"
    else:
        productivity = "Low"
    
    # Identify risks
    risk = "None"
    advice = ""
    
    if recent_sleep < 6:
        risk = "Fatigue"
        advice = "Prioritize 7+ hours of sleep tonight to recharge."
    elif recent_screen > 7:
        risk = "Distraction"
        advice = "Reduce screen time tonight for better focus tomorrow."
    elif recent_study < 2 and all_avg_study > 3:
        risk = "Burnout"
        advice = "You've been studying less lately. Take a short break and reset."
    elif productivity == "High":
        advice = "You're on a roll! Keep your routine consistent."
    elif productivity == "Medium":
        advice = "Small tweak: reduce screen time or add 30 min of study."
    else:
        advice = "Focus on sleep and minimize distractions tomorrow."
    
    # Confidence based on data quantity
    confidence = min(30 + len(entries) * 10, 90)
    
    return PredictionResponse(
        productivity=productivity,
        risk=risk,
        advice=advice,
        confidence=confidence
    )