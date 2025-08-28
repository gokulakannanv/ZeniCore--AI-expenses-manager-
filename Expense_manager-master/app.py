# app.py
from flask import Flask, render_template, request, redirect, url_for, flash,g
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
import plotly.express as px
import pandas as pd


import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

from datetime import date

 

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(10), nullable=False)

class Settings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True)
    income = db.Column(db.Float, default=0.0)
    reset_frequency = db.Column(db.String(20), default='monthly')
    last_reset = db.Column(db.DateTime, default=datetime.now)

with app.app_context():
    db.create_all()

# Scheduler for income reset
def reset_income_job():
    with app.app_context():
        now = datetime.now()
        users = User.query.all()
        for user in users:
            settings = Settings.query.filter_by(user_id=user.id).first()
            if settings:
                if settings.reset_frequency == 'monthly' and now.day == 1:
                    settings.income = 0.0
                    settings.last_reset = now
                elif settings.reset_frequency == 'weekly' and now.weekday() == 0:  # Monday
                    settings.income = 0.0
                    settings.last_reset = now
        db.session.commit()

scheduler = BackgroundScheduler()
scheduler.add_job(func=reset_income_job, trigger='cron', day_of_week='mon-sun', hour=0, minute=0)
scheduler.start()

# Flask-Login setup
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
@login_required
def index():
    ##print(current_user.get_id())
    user_id = current_user.get_id()
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    total = sum(expense.amount for expense in expenses)
    settings = Settings.query.filter_by(user_id=current_user.id).first()
    today = date.today().strftime("%Y-%m-%d")
    income = settings.income 
    #print(income,user_id)
    return render_template('index.html', 
                         expenses=expenses,
                         total=total,
                         settings=settings,
                         today=today,inhand=income-total)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        
        new_user = User(
            username=username,
            password=generate_password_hash(password)
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create default settings
        settings = Settings(user_id=new_user.id)
        db.session.add(settings)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('index'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('home'))
        
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/analysis')
@login_required
def analysis():
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    
    # Create DataFrame for visualization
    df = pd.DataFrame([(e.category, e.amount) for e in expenses], 
                     columns=['Category', 'Amount'])
    
    # Create pie chart
    fig = px.pie(df, values='Amount', names='Category', 
             title='Expense Distribution by Category',
             color_discrete_sequence=[
        '#FFD700',  # Bright Gold
        '#00FFFF',  # Cyan
        '#FF69B4',  # Hot Pink
        '#7CFC00',  # Lawn Green
        '#FF4500',  # Orange Red
        '#1E90FF',  # Dodger Blue
        '#DA70D6'   # Orchid
    ])
    
    fig.update_layout(
    paper_bgcolor='#0d0d0d',
    plot_bgcolor='#1a1a1a',
    font=dict(color='white'),
    title_font=dict(color='#FFD700', size=20),
    legend=dict(
        font=dict(color='white'),
        bgcolor='#1a1a1a',
        bordercolor='#FFD700',
        borderwidth=1
    )
)
    chart = fig.to_html()
    
    # Create bar chart
    grouped_df = df.groupby('Category').sum().reset_index()

    fig2 = px.bar(grouped_df, x='Category', y='Amount', 
              title='Total Expenses by Category',
              color='Category',
              color_discrete_sequence=['#FFD700', '#A0522D', '#8B8000', '#444444'])
    
    fig2.update_layout(
    paper_bgcolor='#0d0d0d',
    plot_bgcolor='#1a1a1a',
    font=dict(color='white'),
    title_font=dict(color='#FFD700', size=20),
    xaxis=dict(title='Category', color='white', linecolor='#FFD700'),
    yaxis=dict(title='Amount', color='white', linecolor='#FFD700'),
    legend=dict(font=dict(color='white'), bgcolor='#1a1a1a', bordercolor='#FFD700', borderwidth=1)
)
    
    chart2 = fig2.to_html()

    return render_template('analysis.html', chart=chart, chart2=chart2)

'''
@app.route('/dashboard')
@login_required
def index():
    expenses = Expense.query.all()
    setting = Settings.query.all()
    ##print([s.income for s in setting][0])
    income = [s.income for s in setting][0]
    today = date.today().strftime("%Y-%m-%d")
    #print(today)
    total = sum(expense.amount for expense in expenses)
    settings = Settings.query.first()
    return render_template('index.html', 
                         expenses=expenses,
                         total=total,
                         settings=settings, today=today,inhand=income-total)
'''
@app.route('/add', methods=['POST'])
@login_required
def add_expense():
    name = request.form['name']
    amount = float(request.form['amount'])
    category = request.form['category']
    date = request.form['date'] or datetime.today().strftime('%Y-%m-%d')
    user_id = current_user.get_id()
    new_expense = Expense(
        user_id=user_id,
        name=name,
        amount=amount,
        category=category,
        date=date
    )
    
    db.session.add(new_expense)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_expense(id):
    expense = Expense.query.get_or_404(id)
    
    if request.method == 'POST':
        expense.name = request.form['name']
        expense.amount = float(request.form['amount'])
        expense.category = request.form['category']
        expense.date = request.form['date']
        
        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('edit.html', expense=expense)

@app.route('/delete/<int:id>')
@login_required
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    db.session.delete(expense)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/income', methods=['GET', 'POST'])
@login_required
def income():
    settings = Settings.query.filter_by(user_id=current_user.get_id()).first()
    ##print(settings)
    if not settings:
        settings = Settings(income=0.0,user_id=current_user.get_id())
        db.session.add(settings)
        db.session.commit()
    
    if request.method == 'POST':
        settings.income = float(request.form['income'])
        settings.reset_frequency = (request.form['reset_frequency'])
        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('income.html', settings=settings)

@app.route('/ai')
@login_required
def ai_report():
    
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    settings = Settings.query.filter_by(user_id=current_user.id).first()
    
    if not expenses or not settings:
        return render_template("ai.html", report="No data available for analysis.")

    total_expense = sum(e.amount for e in expenses)
    income = settings.income
    savings = income - total_expense

    category_totals = {}
    for e in expenses:
        category_totals[e.category] = category_totals.get(e.category, 0) + e.amount

    summary = f"Income: ₹{income}\nTotal Expenses: ₹{total_expense}\nSavings: ₹{savings}\n"
    summary += "Expenses by Category:\n"
    for cat, amt in category_totals.items():
        summary += f"- {cat}: ₹{amt}\n"

    prompt = f"""
You are a financial advisor. Analyze this data and provide a clear, professional report with suggestions to save more:

{summary}
"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",  
            messages=[{"role": "user", "content": prompt}]
        )
        ai_text = response['choices'][0]['message']['content']
    except Exception as e:
        ai_text = f"Failed to generate report:{e}"

    return render_template("ai.html",report=ai_text)


@app.route('/home')
@login_required
def home():
    return render_template('home.html')




if __name__ == '__main__':
    app.run(debug=True)