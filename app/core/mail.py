from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from environs import Env

env = Env()
env.read_env()

mail_config = ConnectionConfig(
    MAIL_USERNAME=env.str("MAIL_USERNAME"),
    MAIL_PASSWORD=env.str("MAIL_PASSWORD"),
    MAIL_FROM=env.str("MAIL_FROM"),
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
)

fm = FastMail(mail_config)


async def send_reset_email(email_to: str, reset_code: str):
    message = MessageSchema(
        subject="Parolni tiklash kodi",
        recipients=[email_to],
        body=f"""
        <h2>Parolni tiklash</h2>
        <p>Sizning tasdiqlash kodingiz: <b>{reset_code}</b></p>
        <p>Bu kod 15 daqiqa amal qiladi.</p>
        """,
        subtype=MessageType.html,
    )
    await fm.send_message(message)