from app.pet import AIPetChatbot

class AIPetAdapter:
    def __init__(self, name, student):
        self.pet = AIPetChatbot(name, student)

    def respond(self, message):
        mood = self.pet.analyze_mood(message)
        return self.pet.respond(message, mood)

    def customize(self, outfit):
        return self.pet.customize(outfit)
