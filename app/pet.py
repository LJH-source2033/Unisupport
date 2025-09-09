import random
import time
import functools

# Timer decorator: Record the running time of functions and print logs when it exceeds 0.1 seconds
def time_decorator(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        value = func(*args, **kwargs)
        duration = time.time() - start

        if duration >= 0.1:
            print("[Timer] %s ran in %s sec" % (func.__name__ , duration))
        return value
    return wrapper

# Class of chatbot
class AIPetChatbot:
    def __init__(self, name, student):
        self.name = name
        self.student = student
        self.outfit = "Default"  # current outfit
        self.responses = {  # response dictionary
            "positive": [
                "Great to hear you're doing well!",
                "You're rocking it!",
                "Keep shining!"
            ],
            "negative": [
                "I'm here for you. Want to talk?",
                "Maybe try a stress test on the Mental Health page.",
                "Let’s take a deep breath together."
            ],
            "neutral": [
                "Hey, what's up?",
                "How's your day going?",
                "Tell me something fun!"
            ]
        }

    # Analyzes mood in massage
    def analyze_mood(self, message):
        positive_words = ["happy", "great", "awesome", "good", "excited", "love", "fantastic", "joy"]
        negative_words = ["sad", "stressed", "bad", "anxious", "tired", "depressed", "angry", "lonely"]

        message = message.lower()
        pos_count = sum(word in message for word in positive_words)
        neg_count = sum(word in message for word in negative_words)

        if pos_count > neg_count:
            return "positive"
        elif neg_count > pos_count:
            return "negative"
        else:
            return "neutral"

    # Generates response
    @time_decorator
    def respond(self, message, mood):
        response = random.choice(self.responses.get(mood, self.responses["neutral"]))
        return f"{self.name} ({self.outfit}): {response}"

    # Changes pet outfit
    def customize(self, outfit):
        self.outfit = outfit
        return f"{self.name} is now wearing {outfit}!"