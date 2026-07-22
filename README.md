# 📊 Habit Analyzer

A full-stack habit tracking and analytics application that helps users build productive routines by tracking daily habits and providing meaningful insights through data analysis.

The project consists of a **FastAPI backend** for authentication, habit management, and analytics, along with a **Django frontend** that offers an intuitive dashboard for users.

---

## 🚀 Features

### 👤 User Authentication
- Secure user registration
- JWT-based login authentication
- Protected API endpoints

### 📅 Habit Tracking
Track your daily:
- 📚 Study Hours
- 😴 Sleep Hours
- 📱 Screen Time

### 📈 Analytics Dashboard
Gain valuable insights with:
- Daily productivity score
- Habit trends over time
- Average statistics
- Best & worst performing days
- Productivity streak tracking
- Habit correlations
- Smart insights and recommendations
- Productivity prediction
- Habit anomaly detection

---

## 🛠️ Tech Stack

### Frontend
- Django
- HTML
- CSS
- Bootstrap

### Backend
- FastAPI
- SQLAlchemy
- JWT Authentication
- Pydantic

### Database
- SQLite

### Data Analytics
- Pandas

---

## 📂 Project Structure

```
Habit-Analyzer/
│
├── Backend/
│   ├── FastAPI REST API
│   ├── Authentication
│   ├── Analytics Engine
│   ├── Database Models
│   └── SQLite Database
│
├── Frontend/
│   ├── Django Project
│   ├── Templates
│   ├── Static Files
│   └── Dashboard UI
│
└── start.bat
```

---

## 📊 Analytics Provided

The application automatically calculates:

- 📈 Daily Productivity Score
- 🔥 Current & Longest Habit Streak
- 📚 Average Study Hours
- 😴 Average Sleep Hours
- 📱 Average Screen Time
- ⭐ Best Performing Day
- 📉 Worst Performing Day
- 📊 Habit Correlation Analysis
- ⚠️ Habit Anomaly Detection
- 🤖 Productivity Prediction
- 💡 Personalized Insights

---

## 🔐 Authentication

The backend uses **JWT (JSON Web Tokens)** for secure authentication.

Available endpoints include:

- User Signup
- User Login
- Create Habit Entry
- View Habit History
- Analytics Endpoints

---

## ⚙️ Installation

### Clone the repository

```bash
git clone https://github.com/Devansh157/Habit-Analyzer.git

cd Habit-Analyzer
```

---

### Backend Setup

```bash
cd Backend

pip install -r requirements.txt

uvicorn main:app --reload
```

Backend runs on:

```
http://127.0.0.1:8000
```

---

### Frontend Setup

```bash
cd Frontend

pip install -r requirements.txt

python manage.py migrate

python manage.py runserver
```

Frontend runs on:

```
http://127.0.0.1:8000
```

---

## 📸 Screenshots

Add screenshots of:

- Login Page
- Dashboard
- Analytics
- Habit Tracking Form

Example:

```
screenshots/
├── login.png
├── dashboard.png
├── analytics.png
└── habits.png
```

---

## 🎯 Future Improvements

- Email reminders
- Mobile responsive UI
- Habit categories
- Calendar view
- AI-powered habit recommendations
- Export analytics as PDF/CSV
- Weekly & Monthly reports
- Dark mode

---

## 📚 Learning Outcomes

This project demonstrates practical knowledge of:

- REST API Development
- FastAPI
- Django
- SQLAlchemy ORM
- Authentication with JWT
- Data Analysis using Pandas
- CRUD Operations
- Database Design
- Full-Stack Web Development

---

## 👨‍💻 Author

**Devansh Kolhe**

Computer Science Engineering Student

Interested in:
- Full Stack Development
- Backend Development
- Machine Learning
- Data Analytics

---

## ⭐ Support

If you found this project helpful, consider giving it a ⭐ on GitHub!
