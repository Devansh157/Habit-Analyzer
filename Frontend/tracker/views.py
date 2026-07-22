import requests
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings

FASTAPI_URL = settings.FASTAPI_BASE_URL

def signup_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        response = requests.post(f"{FASTAPI_URL}/signup", json={
            "email": email,
            "username": username,
            "password": password
        })
        if response.status_code == 201:
            messages.success(request, "Account created! Please log in.")
            return redirect('login')
        else:
            error = response.json().get('detail', 'Signup failed')
            messages.error(request, error)
    return render(request, 'tracker/signup.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        response = requests.post(f"{FASTAPI_URL}/token", params={
            "username": username,
            "password": password
        })
        if response.status_code == 200:
            token_data = response.json()
            request.session['access_token'] = token_data['access_token']
            request.session['username'] = username
            messages.success(request, f"Welcome, {username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'tracker/login.html')

def logout_view(request):
    request.session.flush()
    messages.success(request, "Logged out.")
    return redirect('login')

def dashboard(request):
    token = request.session.get('access_token')
    if not token:
        return redirect('login')
    
    headers = {"Authorization": f"Bearer {token}"}
    habits_resp = requests.get(f"{FASTAPI_URL}/habits", headers=headers)
    habits = habits_resp.json() if habits_resp.status_code == 200 else []
    
    return render(request, 'tracker/dashboard.html', {'habits': habits})

def add_habit(request):
    token = request.session.get('access_token')
    if not token:
        return redirect('login')
    
    if request.method == 'POST':
        data = {
            "date": request.POST.get('date'),
            "study_hours": float(request.POST.get('study_hours', 0)),
            "sleep_hours": float(request.POST.get('sleep_hours', 0)),
            "screen_time_hours": float(request.POST.get('screen_time_hours', 0))
        }
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.post(f"{FASTAPI_URL}/habits", json=data, headers=headers)
        if response.status_code == 201:
            messages.success(request, "Habit logged!")
            return redirect('dashboard')
        else:
            error = response.json().get('detail', 'Failed to log habit')
            messages.error(request, error)
    return render(request, 'tracker/add_habit.html')

def analytics(request):
    token = request.session.get('access_token')
    if not token:
        return redirect('login')
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Existing calls
    summary_resp = requests.get(f"{FASTAPI_URL}/analytics/summary", headers=headers)
    streaks_resp = requests.get(f"{FASTAPI_URL}/analytics/streaks", headers=headers)
    corr_resp = requests.get(f"{FASTAPI_URL}/analytics/correlations", headers=headers)
    anomalies_resp = requests.get(f"{FASTAPI_URL}/analytics/anomalies", headers=headers)
    
    # NEW: Trend data
    trends_resp = requests.get(f"{FASTAPI_URL}/analytics/trends?days=7", headers=headers)
    trends = trends_resp.json() if trends_resp.status_code == 200 else []


    # NEW: Insights
    insights_resp = requests.get(f"{FASTAPI_URL}/analytics/insights", headers=headers)
    insights = insights_resp.json() if insights_resp.status_code == 200 else []


    # NEW: Prediction
    prediction_resp = requests.get(f"{FASTAPI_URL}/analytics/prediction", headers=headers)
    prediction = prediction_resp.json() if prediction_resp.status_code == 200 else None
    
    context = {
        'summary': summary_resp.json() if summary_resp.status_code == 200 else None,
        'streaks': streaks_resp.json() if streaks_resp.status_code == 200 else None,
        'correlations': corr_resp.json() if corr_resp.status_code == 200 else None,
        'anomalies': anomalies_resp.json() if anomalies_resp.status_code == 200 else [],
        'trends': trends,  # <-- NEW
        'insights': insights,  # <-- NEW
        'prediction': prediction,
    }
    return render(request, 'tracker/analytics.html', context)