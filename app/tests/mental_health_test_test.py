from app.models import MentalTestRecord

# positive test case: submit test
def test_submit_test(login_student, test_client):
    test_data = {
        'user_id': 1,
        'answers': [1, 2, 3, 2, 1, 2, 3, 1, 2, 1],
        'test_name': 'depression'
    }
    response = test_client.post('/submit_test', json=test_data)
    assert response.status_code == 200
    assert b'total_score' in response.data

    # check if result is recorded
    record = MentalTestRecord.query.first()
    assert record is not None
    assert record.test_name == 'depression'

# negative test case: submit invalid test data
def test_submit_test_invalid_data(login_student, test_client):
    # incomplete data
    test_data = {
        'answers': [1, 2, 3],
        'test_name': 'depression'
    }
    response = test_client.post('/submit_test', json=test_data)
    assert response.status_code == 400
    assert b'Missing user_id or answers' in response.data