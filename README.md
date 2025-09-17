# ZeniCore--AI-expenses-manager-

A simple Flask web app to **track expenses, manage income, view charts, and get AI-powered financial advice**.  
Built with **Flask, Bootstrap, Plotly, and OpenAI**.

---

## 🚀 Features
- User register/login/logout (secure authentication)
- Add, edit, delete expenses with categories & dates
- Set/reset income (weekly or monthly auto-reset)
- Interactive charts (Pie & Bar) with Plotly
- AI-powered financial advice (via OpenAI API)
- Bootstrap responsive UI

---

## 🛠 Tech Stack
- Backend: Flask, Flask-Login, SQLAlchemy, APScheduler
- Database: SQLite (default)
- Frontend: HTML + Bootstrap
- Data & Charts: Pandas, Plotly
- AI: OpenAI API

---

## 📂 Project Structure
	├── app.py 
	├── templates/ # HTML templates (Bootstrap)
	├── static/ # CSS/JS if needed
	├── expenses.db # SQLite database (auto-created)
	├── requirements.txt
	└── README.md

 
---

## ⚙️ Installation

1. Clone the repo
```bash
git clone https://github.com/<gokulakannanv>/ZeniCore--AI-expenses-manager-
cd ZeniCore--AI-expenses-manager-
```

2. Create virtual environment & install dependencies
```
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Create .env file and add:
```
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-api-key
```

4. Run the App
```
python app.py

```
Open http://localhost:5000


📊 Usage

-Register/Login

-Add income & expenses

-View balance on dashboard

-Check charts in Analysis

-Get AI financial report in AI Report

📜 License

MIT License
```

---

👉 This version is **short, simple, and GitHub-ready**.  

Do you want me to also make a **fancy version with badges (Python, Flask, License, etc.)** for GitHub profile style?
```

