from app import db
from app.models import User, Student, Doctor, Manager

# reset database
def reset_db():
    db.drop_all()
    db.create_all()
    s1 = Student(username='amy', email='a@b.com', school='UOB',nickname='amy',age=23,gender='female',major='MSc',grade='70',role='student')
    s1.set_password('amy.pw')
    s2 = Student(username='tom', email='t@b.com',  school='UOB')
    s2.set_password('tom.pw')
    d1= Doctor(username='Dr. Emily Chen',email='1@1.com',available_dates='Monday',location='Room 201')
    d1.set_password('Dr. Emily Chen.pw')
    d2 = Doctor(username='Dr. Michael Wong', email='2@1.com', available_dates='Monday',
                location='Room 208')
    d2.set_password('Dr. Michael Wong.pw')
    d3 = Doctor(username='Dr. Sarah Johnson', email='3@1.com', available_dates='Tuesday',
                location='Room 202')
    d3.set_password('Dr. Sarah Johnson.pw')
    d4 = Doctor(username='Dr. David Kim', email='4@1.com', available_dates='Friday',
                location='Room 213')
    d4.set_password('Dr. David Kim.pw')
    d5 = Doctor(username='Dr. Rachel Patel', email='5@1.com', available_dates='Friday',
                location='Room 215')
    d5.set_password('Dr. Rachel Patel.pw')
    d6 = Doctor(username='Dr. James Wilson', email='6@1.com', available_dates='Wednesday',
                location='Room 204')
    d6.set_password('Dr. James Wilson.pw')
    d7 = Doctor(username='Dr. Olivia Martin', email='7@1.com', available_dates='Wednesday',
                location='Room 224')
    d7.set_password('Dr. Olivia Martin.pw')
    d8 = Doctor(username='Dr. Ethan Taylor', email='8@1.com', available_dates='Tuesday',
                location='Room 222')
    d8.set_password('Dr. Ethan Taylor.pw')
    d9 = Doctor(username='Dr. Sophia Lee', email='9@1.com', available_dates='Thursday',
                location='Room 202')
    d9.set_password('Dr. Sophia Lee.pw')
    d10 = Doctor(username='Dr. Benjamin Harris', email='10@1.com', available_dates='Thursday',
                location='Room 205')
    d10.set_password('Dr. Benjamin Harris.pw')

    m1 = Manager(username='admin1', email='admin1@com', department='Security', phone='1111')
    m1.set_password('admin1.pw')
    m2 = Manager(username='admin2', email='admin2@com', department='Maintainance', phone='2222')
    m2.set_password('admin2.pw')

    db.session.add_all([s1, s2, d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, m1, m2])
    db.session.commit()
