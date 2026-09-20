from pydantic import BaseModel


class LoginModel(BaseModel):
    user_input: str
    password: str


class RefreshTokenModel(BaseModel):
    refresh_token: str


class ChangePasswordModel(BaseModel):
    old_password: str
    new_password1: str
    new_password2: str


class ForgotPasswordModel(BaseModel):
    user_input: str  # email yoki telefon

class ResetPasswordModel(BaseModel):
    user_input: str
    reset_code: str
    new_password1: str
    new_password2: str