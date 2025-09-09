from app.models import ChatHistory

# positive test case: chat with AI pet
def test_chat_pet(login_student, test_client):
    message = {'message': 'Hello, pet!'}
    response = test_client.post('/chat_pet', json=message)
    assert response.status_code == 200
    assert b'response' in response.data

    # check if the history of chatting is recorded
    chat_history = ChatHistory.query.filter_by(user_id=1).all()
    assert len(chat_history) == 2

# negative test case: send an empty message to AI pet
def test_chat_pet_empty_message(login_student, test_client):
    response = test_client.post('/chat_pet', json={'message': ''})
    assert response.status_code == 400
    assert b'No message received' in response.data

# positive test case: view the history of chatting
def test_chat_history(login_student, test_client):
    # create some chatting
    test_client.post('/chat_pet', json={'message': 'Hi'})
    test_client.post('/chat_pet', json={'message': 'How are you?'})

    response = test_client.get('/chat_history')
    assert response.status_code == 200
    assert b'chat_history' in response.data
    assert b'Hi' in response.data
    assert b'How are you?' in response.data

# negative test case: view history without login
def test_chat_history_unauthorized(test_client):
    response = test_client.get('/chat_history', follow_redirects=True)
    assert b'Please log in to access this page' in response.data