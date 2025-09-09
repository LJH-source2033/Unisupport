from app.models import Appointment, Doctor
from app import db

# positive test case: visit appointment page
def test_access_appointment_page(login_student, test_client):
    response = test_client.get('/book_appointment')
    assert response.status_code == 200

# negative test case: make appointment without login
def test_unauthorized_book_appointment(test_client):
    response = test_client.get('/book_appointment', follow_redirects=True)
    assert b'Please log in to access this page' in response.data