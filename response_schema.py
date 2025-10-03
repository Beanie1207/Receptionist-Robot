from pydantic import BaseModel
import enum

class user_intent(enum.Enum):
    Greeting = "Greeting"
    Goodbye = "Goodbye"
    Asking = "Asking"
    Else = "Else"

class structed_response(BaseModel):
    response: str
    intent: user_intent

if __name__ == "__main__":
    intent = user_intent("Greeting")
    print(intent.value)
