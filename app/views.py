import os
from flask import render_template, flash, url_for, request, session, redirect, jsonify, abort
from flask_login import login_user, current_user, logout_user, login_required
from app import app, db
from app.forms import LoginForm,AppointmentForm,EditInformationForm
from app.models import User, Student, Doctor, Appointment, MentalTestRecord, Manager,ChatHistory
import random
from app.pet import AIPetChatbot
from app.pet_adapter import AIPetAdapter


# help check test level and return text
def record_message(level):
    if level == "Normal":
        return "You are mentally healthy."
    elif level == "Mild":
        return "Minor issues detected, keep an eye on your mental health."
    elif level == "Moderate":
        return "Moderate symptoms, consider seeking professional help."
    else:
        return "Severe symptoms detected, immediate help recommended."

# homepage after login
@app.route('/')
@login_required
def home():
    template_args = {
        'title': 'Home',
        'appointments': [],
        'records': [],
        'record_message': record_message
    }

    if current_user.role=='student':
        # if student login, get appointment and of the student
        template_args['appointments'] = Appointment.query.filter_by(
            student_id=current_user.id
        ).order_by(Appointment.date).all()

        template_args['records'] = MentalTestRecord.query.filter_by(
            user_id=current_user.id
        ).order_by(MentalTestRecord.date.desc()).all()

    # set mood of AI pet chatbot
    moods = [
        "Feel happy 😄",
        "Fell sleepy 🥱",
        "Excited to see you! 🤩",
        "Thinking deep thoughts 🤔",
        "Want to play! 🐾"
    ]
    pet_status=random.choice(moods)
    template_args['pet_status']=pet_status

    return render_template('home.html', **template_args)

# manager can see all users
@app.route('/admin/users')
@login_required
def admin_users():
    if current_user.role!='manager':
        # if not manager login, raise error
        return render_template('errors/403.html'),403
    users = User.query.all()
    return render_template('admin/user_list.html', users=users, title="User Management")

# manager can edit users
@app.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    if current_user.role!='manager':
        # if not manager login, raise error
        return render_template('errors/403.html'), 403
    user=User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.username = request.form['username']
        user.email = request.form['email']
        user.role = request.form['role']
        db.session.commit()
        flash("User updated successfully.")
        return redirect(url_for('admin_users'))

    return render_template('admin/edit_user.html', user=user, title="Edit User")

# manager can check all appointments
@app.route('/appointments')
@login_required
def appointments():
    if current_user.role != 'manager':
        # if not manager login, flash massage
        flash('Access denied.')
        return redirect(url_for('home'))
    appointments = Appointment.query.all()
    return render_template('appointments.html', title="appointments", appointments=appointments)

# manager can edit appointments
@app.route('/appointments/edit/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def edit_appointment(appointment_id):
    if current_user.role!='manager':
        # if not manager login, flash massage
        flash('Access denied.')
        return redirect(url_for('home'))
    appointment = Appointment.query.get(appointment_id)
    doctors = User.query.filter_by(role='doctor').all()
    if request.method == 'POST':
        appointment.date = request.form['date']
        appointment.time = request.form['time']
        appointment.doctor_id = request.form['doctor_id']
        appointment.status = request.form['status']
        db.session.commit()
        flash('Appointment updated.')
        return redirect(url_for('appointments'))

    return render_template('admin/edit_appointment.html',title="edit_appointments", appointment=appointment, doctors=doctors)

# doctor can see their appointments
@app.route('/doctor/appointments')
@login_required
def doctor_appointments():
    if current_user.role != 'doctor':
        # if not doctor login, flash massage
        return redirect(url_for('home'))
    pending = Appointment.query.filter_by(
        doctor_id=current_user.id,
        status='pending'
    ).all()
    confirmed = Appointment.query.filter_by(
        doctor_id=current_user.id,
        status='confirmed'
    ).all()
    return render_template('doctor/appointments.html',pending=pending,confirmed=confirmed,title="Appointments")

# A transitional interface of mental health test
@app.route('/Mental_Health_Test', methods=['GET', 'POST'])
def Mental_Health_Test():
    return render_template('mental_health_test.html', title="Mental_Health_Test")

# show test list of mental health test
@app.route('/select_test')
def select_test():
    test_types = ['depression', 'anxiety', 'stress', 'career_assessment', 'adhd', 'mmpi']
    return render_template('select_test.html', test_types=test_types,title="select_test")

# load questions by test name
@app.route('/test_centre/<test_name>')
def test_centre(test_name):
    questions={
        'anxiety': [
            "How often do you feel nervous or anxious?",
            "Do you worry excessively?",
            "Do you find it hard to relax?",
            "Do you avoid social situations?",
            "Do you experience panic attacks?",
            "Do you have trouble falling asleep due to worry?",
            "Do you often expect the worst to happen?",
            "Do you feel restless or on edge?",
            "Do you avoid situations because of fear?",
            "Do you experience physical symptoms like sweating or trembling?"
        ],
        'depression': [
            "How often do you feel down or hopeless?",
            "Do you lose interest in activities you used to enjoy?",
            "Do you feel fatigued easily?",
            "Do you have trouble concentrating?",
            "Do you feel hopeless about the future?",
            "Do you experience sleep problems?",
            "Do you have feelings of worthlessness?",
            "Do you think life is not worth living?",
            "Are you moving or speaking more slowly than usual?",
            "Do you feel detached from others?"
        ],
        'stress': [
            "How often do you feel overwhelmed?",
            "Do you have difficulty controlling irritability?",
            "Do you find it hard to relax after work?",
            "Do you experience headaches frequently?",
            "Do you have trouble sleeping due to worries?",
            "Do you feel pressure to meet deadlines?",
            "Do you get easily frustrated?",
            "Do you feel nervous or tense most of the day?",
            "Do you feel you have too many responsibilities?",
            "Do you experience chest pain or rapid heartbeat?"
        ],
        'career_assessment': [
            "Do you feel satisfied with your current career?",
            "Are you interested in learning new professional skills?",
            "Do you prefer working independently?",
            "Do you like working with teams?",
            "Do you feel motivated at work?",
            "Do you enjoy problem-solving activities?",
            "Are you comfortable leading others?",
            "Do you seek opportunities for promotion?",
            "Do you enjoy creative tasks?",
            "Do you prefer a structured work environment?"
        ],
        'adhd': [
            "Do you find it hard to pay attention for long periods?",
            "Do you often make careless mistakes?",
            "Do you have difficulty organizing tasks?",
            "Do you frequently lose things necessary for tasks?",
            "Do you easily get distracted by external stimuli?",
            "Do you avoid tasks that require sustained mental effort?",
            "Do you feel restless or fidgety?",
            "Do you often interrupt conversations?",
            "Do you have trouble waiting your turn?",
            "Do you talk excessively without thinking?"
        ],
        'mmpi': [
            "Do you often feel sad without reason?",
            "Do you worry about your health constantly?",
            "Do you prefer to avoid large social gatherings?",
            "Do you feel that others are against you?",
            "Do you experience sudden mood changes?",
            "Do you have trouble trusting people?",
            "Do you frequently feel tired even after resting?",
            "Do you feel overwhelmed by daily tasks?",
            "Do you hear or see things others do not?",
            "Do you struggle with self-esteem issues?"
        ]
    }
    questions = questions.get(test_name, [])
    return render_template('test_centre.html', title="Test Centre", test_name=test_name, questions=questions)


# return page for appointment
@app.route('/Doctor_Appointment', methods=['GET', 'POST'])
def Doctor_Appointment():
    return render_template('Doctor_Appointment.html',title="Doctor_Appointment")

# student can edit individual information except grades
@app.route('/edit_information', methods=['GET', 'POST'])
@login_required
def edit_information():
    form=EditInformationForm()
    if form.validate_on_submit():
        current_user.nickname = form.nickname.data
        current_user.age = form.age.data
        current_user.gender = form.gender.data
        current_user.school = form.school.data
        current_user.major = form.major.data
        current_user.grade = form.grade.data
        db.session.commit()
        flash('Successfully update!')
        return redirect(url_for('home'))
    if request.method == 'GET':
        form.nickname.data = current_user.nickname
        form.age.data = current_user.age
        form.gender.data = current_user.gender
        form.school.data = current_user.school
        form.major.data = current_user.major
        form.grade.data = current_user.grade
    return render_template('edit_information.html', title="Edit Information", form=form)

# test submit
@app.route('/submit_test', methods=['POST'])
def submit_test():
    data=request.get_json()
    user_id=data.get('user_id')
    answers=data.get('answers', [])
    test_name=data.get('test_name', 'General Test')
    if not user_id or not answers:
    # if user's id doesn't exist or answers are null, raise error
        return jsonify({"error": "Missing user_id or answers"}), 400
    total_score = sum(answers)

    # Generate result of mental health test according to test scores
    if total_score <= 10:
        level = "Normal"
    elif total_score <= 20:
        level = "Mild"
    elif total_score <= 25:
        level = "Moderate"
    else:
        level = "Severe"

    # Record the test results
    record = MentalTestRecord(
        user_id=user_id,
        test_name=test_name,
        score=total_score,
        level=level
    )
    db.session.add(record)
    db.session.commit()
    current_user.add_badge(badge_name='submit_test')

    # give feedback and advice to student
    if level == "Normal":
        message = "Your mental state is normal. Keep it up!"
    elif level in ["Mild", "Moderate"]:
        message = f"Your mental state is: {level}. We recommend you take care of yourself and seek support if needed."
    else:
        counselor = random.choice([
            "Dr. Emily Chen", "Dr. Michael Wong", "Dr. Sarah Johnson",
            "Dr. David Kim", "Dr. Rachel Patel", "Dr. James Wilson",
            "Dr. Olivia Martin", "Dr. Ethan Taylor", "Dr. Sophia Lee", "Dr. Benjamin Harris"
        ])
        message = f"Severe mental distress detected. Crisis alert triggered. Counselor assigned: {counselor}."

    return jsonify({
        "total_score": total_score,
        "level": level,
        "message": message
    })

# get records for one user
@app.route('/get_test_records/<int:user_id>', methods=['GET'])
def get_test_records(user_id):
    records=MentalTestRecord.query.filter_by(user_id=user_id).order_by(MentalTestRecord.date.desc()).all()
    result=[]
    for r in records:
        result.append({
            "test_name": r.test_name,
            "score": r.score,
            "level": r.level,
            "date": r.date.strftime("%Y-%m-%d")
        })

    return jsonify(result)

# all test records
@app.route('/records', methods=['GET'])
def get_records():
    records=MentalTestRecord.query.all()
    return jsonify([
        {
            "id": r.id,
            "user_id": r.user_id,
            "test_name": r.test_name,
            "score": r.score,
            "level": r.level,
            "date": r.date.strftime('%Y-%m-%d %H:%M:%S')
        } for r in records
    ])

# student can make appointment with doctors
@app.route('/book_appointment', methods=['GET', 'POST'])
@login_required
def book_appointment():
    form = AppointmentForm()
    doctors = Doctor.query.all()
    form.doctor.choices = [(d.id, d.username) for d in doctors]

    if form.validate_on_submit():
        if current_user.role != 'student':
        # if not student login, flash message.
            flash('Only students can book appointments.')
            return redirect(url_for('home'))

        # create appointment and associate to student and doctor, default statu is pending
        appointment = Appointment(
            date=form.date.data,
            time=form.time.data,
            doctor_id=form.doctor.data,
            student_id=current_user.id,
            status = 'pending'
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment booked successfully!')
        # 创建badge
        current_user.add_badge(badge_name='appointment')
        return redirect(url_for('home'))

    return render_template('book_appointment.html', title='book_appointment',form=form)

# doctor can choose to confirm or reject the appointment
@app.route('/handle_appointment/<int:appt_id>/<action>', methods=['POST'])
@login_required
def handle_appointment(appt_id, action):
    if current_user.role != 'doctor':
    # if not doctor login, raise error
        abort(403)
    appointment = Appointment.query.get_or_404(appt_id)
    if appointment.doctor_id != current_user.id:
    # if appointment is not belong to the doctor logon now, raise error
        abort(403)
    if action == 'confirm':
        appointment.status = 'confirmed'
    elif action == 'reject':
        appointment.status = 'rejected'
    else:
        abort(400)
    db.session.commit()
    flash(f'Appointment {action}ed successfully')
    return redirect(url_for('doctor_appointments'))

# student can check their badges
@app.route("/badges")
@login_required
def my_badges():
    if current_user.role!='student':
        return redirect(url_for("home"))
    return render_template("badges.html", badges=current_user.badges,title='Badges')

# talk to AI pet
@app.route('/chat_pet', methods=['POST','GET'])
@login_required
def chat_pet():
    message=request.json.get('message')
    if not message:
        return jsonify({'response': 'No message received.'}), 400

    # record user message history
    user_msg = ChatHistory(user_id=current_user.id, sender='user', message=message)
    db.session.add(user_msg)
    # Initialize AI pet adapter, which can be connected to different models in the future
    pet_adapter = AIPetAdapter("Buddy", current_user)
    response = pet_adapter.respond(message)

    # record pet message history
    pet_msg = ChatHistory(user_id=current_user.id, sender='pet', message=response)
    db.session.add(pet_msg)
    db.session.commit()
    return jsonify({'response': response})

# view pet chat history
@app.route('/chat_history')
@login_required
def chat_history():
    history = ChatHistory.query.filter_by(user_id=current_user.id).order_by(ChatHistory.timestamp.desc()).all()
    return render_template('chat_history.html', history=history,title='chat_history')

# login for different users
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    form = LoginForm()
    if form.validate_on_submit():
        role = form.role.data
        user = User.query.filter_by(username=form.username.data, role=role).first()
        if user is None or not user.check_password(form.password.data):
        # if user is not exist or password is incorrect, flash message
            flash('Invalid username, password or role')
            return redirect(url_for('login'))
        login_user(user, remember=True)
        # redirect to different page according to different role of login user
        if role == 'student':
            return redirect(url_for('home'))
        elif role == 'doctor':
            return redirect(url_for('doctor_appointments'))
        elif role == 'manager':
            return redirect(url_for('admin_users'))

    return render_template('login.html', title='Sign In', form=form)

# logout
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

# error
@app.errorhandler(403)
def error_403(error):
    return render_template('errors/403.html', title='Error'), 403

@app.errorhandler(404)
def error_404(error):
    return render_template('errors/404.html', title='Error'), 404

@app.errorhandler(413)
def error_413(error):
    return render_template('errors/413.html', title='Error'), 413

@app.errorhandler(500)
def error_500(error):
    return render_template('errors/500.html', title='Error'), 500
