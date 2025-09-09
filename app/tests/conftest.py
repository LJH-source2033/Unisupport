import pytest
from app import app, db
from app.models import User, Student, Doctor, Appointment, MentalTestRecord, ChatHistory
from config import TestConfig
import os


@pytest.fixture(scope='module')
def test_client():
    # set test database
    app.config.from_object(TestConfig)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    # set test client
    testing_client = app.test_client()

    # set context
    ctx = app.app_context()
    ctx.push()

    yield testing_client

    # delete data after testing
    ctx.pop()


@pytest.fixture(scope='function')
def init_database(test_client):
    # create database
    db.create_all()

    # adding data
    student = Student(
        username='test_student',
        email='student@test.com',
        role='student',
        nickname='Test Student'
    )
    student.set_password('password')
    db.session.add(student)

    doctor = Doctor(
        username='test_doctor',
        email='doctor@test.com',
        role='doctor'
    )
    doctor.set_password('password')
    db.session.add(doctor)

    db.session.commit()

    yield db

    # delete data after testing
    db.session.remove()
    db.drop_all()


@pytest.fixture(scope='function')
def login_student(test_client, init_database):
    # login with student role
    test_client.post('/login', data={
        'username': 'test_student',
        'password': 'password',
        'role': 'student'
    }, follow_redirects=True)

    yield

    # log out
    test_client.get('/logout')


@pytest.fixture(scope='function')
def login_doctor(test_client, init_database):
    # login with doctor role
    test_client.post('/login', data={
        'username': 'test_doctor',
        'password': 'password',
        'role': 'doctor'
    }, follow_redirects=True)

    yield

    # log out
    test_client.get('/logout')