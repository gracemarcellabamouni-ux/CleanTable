
from flask import render_template, redirect, url_for, request, flash, session, Response
from cleantab.models import db, User, Student, Building, Table
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
import re
from cleantab import app
from random import shuffle
import csv
import io



login_manager = LoginManager(app)
login_manager.login_view = 'login'  # Redirect unauthorized users to login page
login_manager.login_message_category = 'info'

# User loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def validate_password(password):
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    return True, ""

def validate_email(email):
    """Validate email format."""
    email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    if not email_pattern.match(email):
        return False, "Invalid email format"
    return True, "Email is valid"

# Create database tables
with app.app_context():
    db.create_all()

with app.app_context():
    if not User.query.filter_by(username='mjprod_26').first():
        user = User(
            username='mjprod_26',
            email='admin@cleantab.org',
            is_active=True
        )
        user.set_password('Admin@666')
        db.session.add(user)
        db.session.commit()

with app.app_context():
    if not User.query.filter_by(username='BHG').first():
        user = User(
            username='BHG',
            email='admin01@cleantab.org',
            is_active=True
        )
        user.set_password('Admin@one')
        db.session.add(user)
        db.session.commit()


@app.route('/register', methods=['get','post'])
@app.route('/' ,methods=['get','post'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('after'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        # Validation
        errors = []
        if not username or len(username) < 3 or len(username) > 20:
            errors.append('Username must be between 3 and 20 characters.')
        if User.query.filter_by(username=username).first():
            errors.append('Username is already taken.')
        if not email or not validate_email(email) :
            errors.append('Invalid email address.')
        if User.query.filter_by(email=email).first():
            errors.append('Email is already registered.')
        if not password or not validate_password(password):
            errors.append('Password must be at least 6 characters.')


        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html', title='Register', username=username, email=email)

        # Create and save user
        user = User(username=username, email=email,is_active=True)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash(f'Account created for {username}!', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', title='Register')

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('after'))
    
    if request.method == 'POST':
        username = request.form.get('nom')
        password = request.form.get('mdp')

    # Validation
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password) : 
            login_user(user)
            flash('Login successful!')
            return redirect(url_for('after'))
        else:
            flash('Login failed. Check your username or password.')
            return render_template('auth/login.html', title='Login', username=username)

    return render_template('auth/login.html', title='Login')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/after-login')
@login_required 
def after():
    return render_template('admin/after-login.html')


@app.route('/building-choice')
@login_required
def choice():
    return render_template('admin/building-choice.html')

@app.route('/options')
@login_required
def option():
    return render_template('admin/options.html')

@app.route('/students-form', methods=["GET", "POST"])
@login_required
def student():
    n_buildings = request.form.get("building-choice")
    try:
        n_buildings = int(n_buildings)
    except (TypeError, ValueError):
        n_buildings = 1  
    session['built'] = n_buildings
    return render_template('admin/students-form.html', nb_buildings=n_buildings)

@app.route('/students_next-form', methods=["GET", "POST"])
@login_required
def student_next():
    n = session.get("built")
    if not n:
        flash("Le nombre de bâtiments n'a pas été transmis.", "danger")
        return redirect(url_for('student'))
    n = int(n)

    # Récupération de l'avancement
    building = request.form.get("building")
    try:
        building = int(building)
    except (TypeError, ValueError):
        building = 1

    stdent = request.form.get("stdent")
    try:
        stdent = int(stdent)
    except (TypeError, ValueError):
        stdent = 1

    if request.method == "POST":
        last_name = request.form.get("last-name")
        first_name = request.form.get("first-name")

        building_obj = Building.query.filter_by(number=building, user_id=current_user.id).first()
        if not building_obj:
            # Crée le bâtiment s'il n'existe pas (optionnel)
            building_obj = Building(number=building, user_id=current_user.id)
            db.session.add(building_obj)
            db.session.commit()

        # Associer l'étudiant à l'ID du bâtiment
        new_student = Student(last_name=last_name, first_name=first_name, building_id=building_obj.id)
        db.session.add(new_student)
        db.session.commit()

        # Avancer dans la saisie
        stdent += 1
        if stdent > 16:  # 16 étudiants par bâtiment
            stdent = 1
            session['blt'] = building

            building_obj = Building.query.filter_by(number=building, user_id=current_user.id).first()
            students = building_obj.students if building_obj else []

            shuffle(students)
            groups = [students[i*4:(i+1)*4] for i in range(4)]  # 4 groupes de 4
            days_idx = [0, 2, 4, 6]  # index des jours : lundi, mercredi, vendredi, dimanche
            table_html = render_template('admin/table.html', groups=groups, days_idx=days_idx, building=building_obj)

            existing = Table.query.filter_by(number=building, user_id=current_user.id).first()
            if not existing:
                new_table = Table(number=building, user_id=current_user.id, html_content=table_html)
                db.session.add(new_table)
                db.session.commit()
            else:
                existing.html_content = table_html
                db.session.commit()

            building += 1

    if building > n:
        flash("Tous les étudiants ont été enregistrés.", "success")
        return redirect(url_for('nb'))


    return render_template(
        'admin/students-form.html', nb_buildings=n, n_student=stdent, building=building)

@app.route('/nb-building')
@login_required
def nb():
    
    return render_template('admin/nb-building.html')

@app.route('/students-in-building', methods=["POST"])
@login_required
def students_in_building():
    blt = session.get('blt')
    b_num = request.form.get('b-num')
    table_obj = Table.query.filter_by(number=b_num, user_id=current_user.id).first()
    return  table_obj.html_content

@app.route("/pre", methods=["GET", "POST"])
@login_required
def previous_choice():
    return render_template('admin/prev_choice.html')

@app.route("/previous_tab", methods=["GET", "POST"])
@login_required
def previous_tab():
    nbb = request.form.get('b1_num')
    prev_tab = Table.query.filter_by(number=nbb, user_id=current_user.id).first()
    if prev_tab is None:
        return "Aucun tableau trouvé pour ce numéro."
    return prev_tab.html_content
    