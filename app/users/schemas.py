from pydantic import BaseModel


class LoginModel(BaseModel):
    user_input: str  # username, email or phone number
    password: str