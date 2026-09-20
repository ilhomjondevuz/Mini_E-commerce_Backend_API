import os
import random
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Form, File, UploadFile, HTTPException, Depends, Request
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext
from starlette import status

from app.core.dependencies import get_current_user
from app.core.security import create_access_token, create_refresh_token, decode_token, create_reset_token
from app.core.mail import send_reset_email
from app.core.sms import send_reset_sms
from .models import UserRole, User, AuthType
from app.db.database import get_db
from .schemas import LoginModel, RefreshTokenModel, ChangePasswordModel, ForgotPasswordModel, ResetPasswordModel

auth_router = APIRouter(
    prefix="/users",
    tags=["authentication"]
)

UPLOAD_DIR = "media/avatars"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_FILE_SIZE = 5 * 1024 * 1024

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

PHONE_REGEX = r"^(\+998)?[389][0-9]{8}$"
EMAIL_REGEX = r"[^@ \t\r\n]+@[^@ \t\r\n]+\.[^@ \t\r\n]+"
USERNAME_REGEX = r"^[a-z0-9_-]{3,20}$"


async def check_password(password1: str, password2: str) -> bool:
    if password1 != password2:
        raise HTTPException(400, "Parollar mos kelmadi")
    elif len(password1) < 8:
        raise HTTPException(400, "Parol qisqa")
    elif password1.isnumeric():
        raise HTTPException(400, "Parol faqat raqamlardan tashkil topmasligi kerak")
    elif password1.isalpha():
        raise HTTPException(400, "Parol faqat harflardan tashkil topmasligi kerak")
    return True


def save_avatar(avatar: UploadFile, content: bytes) -> str:
    ext = avatar.filename.split(".")[-1].lower() if "." in avatar.filename else None
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Faqat quyidagi formatlar qabul qilinadi: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    filepath = os.path.join(UPLOAD_DIR, str(avatar.filename))

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(content)

    return f"/media/avatars/{str(avatar.filename)}"


@auth_router.post("/register", status_code=201)
async def user_register(
    request: Request,
    username: str = Form(min_length=3, max_length=20),
    email_or_phone: str = Form(...),   # <-- None emas, majburiy qildik
    fullname: str | None = Form(None),
    bio: str | None = Form(None),
    role: UserRole = Form(None),
    password1: str = Form(min_length=8, max_length=200),
    password2: str = Form(min_length=8, max_length=200),
    avatar: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
):
    await check_password(password1, password2)

    if role is None:
        role = UserRole.ORDINARY

    # Username band emasligini tekshirish
    existing = await db.execute(select(User).where(User.username == username))
    if existing.scalar_one_or_none():
        raise HTTPException(400, "Bu username allaqachon band")

    avatar_path_url = None
    if avatar is not None:
        if not avatar.content_type.startswith("image"):
            raise HTTPException(status_code=400, detail="Faqat rasm yuklanishi kerak")

        content = await avatar.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="Fayl hajmi 5MB dan oshmasligi kerak")

        avatar_path_url = save_avatar(avatar, content)

    if not email_or_phone:
        raise HTTPException(
            status_code=400,
            detail="Email yoki telefon raqam kiritilishi shart!"
        )

    if re.fullmatch(PHONE_REGEX, email_or_phone):
        AUTH_TYPE = AuthType.PHONE
        phone = email_or_phone
        email = None
        existing = await db.execute(select(User).where(User.phone == email_or_phone))
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=400,
                detail="Telefon raqam bilan ro'yxatdan o'tilgan!"
            )
    elif re.fullmatch(EMAIL_REGEX, email_or_phone):
        AUTH_TYPE = AuthType.EMAIL
        phone = None
        email = email_or_phone
        existing = await db.execute(select(User).where(User.email == email_or_phone))
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=400,
                detail="Email bilan ro'yxatdan o'tilgan!"
            )
    else:
        raise HTTPException(
            status_code=400,
            detail="email yoki telefon raqam kiriting"
        )

    # Foydalanuvchini yaratish va bazaga saqlash
    new_user = User(
        username=username,
        email=email,
        phone=phone,
        fullname=fullname,
        bio=bio,
        role=role,
        password=pwd_context.hash(password1),
        avatar=avatar_path_url,
        auth_type=AUTH_TYPE
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    host = str(request.base_url).rstrip("/")
    resp_data = {
        "id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "phone": new_user.phone,
        "role": new_user.role,
        "auth_type": new_user.auth_type
    }

    if avatar_path_url is not None:
        resp_data["avatar"] = host + new_user.avatar

    return resp_data

@auth_router.post("/login", status_code=200)
async def user_login(
    request: Request,
    login_model: LoginModel,
    db: AsyncSession = Depends(get_db),
) -> dict:
    user_input = login_model.user_input
    password = login_model.password

    if re.fullmatch(PHONE_REGEX, user_input):
        field = User.phone
    elif re.fullmatch(EMAIL_REGEX, user_input):
        field = User.email
    elif re.fullmatch(USERNAME_REGEX, user_input):
        field = User.username
    else:
        raise HTTPException(
            status_code=400,
            detail="Iltimos, username, telefon raqam yoki email kiriting!"
        )

    existing = await db.execute(select(User).where(field == user_input))
    user = existing.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi!")

    if not pwd_context.verify(password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password!"
        )

    return {
        "token_type": "bearer",
        "access": create_access_token(data={"sub": str(user.id)}),
        "refresh": create_refresh_token(data={"sub": str(user.id)})
    }

@auth_router.get("/me")
async def read_current_user(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "phone": current_user.phone,
        "fullname": current_user.fullname,
    }

@auth_router.post("/refresh", status_code=200)
async def refresh_access_token(
    payload: RefreshTokenModel,
    db: AsyncSession = Depends(get_db),
) -> dict:
    try:
        token_data = decode_token(payload.refresh_token, expected_type="refresh")
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token yaroqsiz yoki muddati tugagan"
        )

    user_id = token_data.get("sub")
    existing = await db.execute(select(User).where(User.id == user_id))
    user = existing.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    new_access_token = create_access_token(data={"sub": str(user.id)})

    return {
        "token_type": "bearer",
        "access": new_access_token,
    }

@auth_router.post("/change-password", status_code=200)
async def change_password(
    payload: ChangePasswordModel,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not pwd_context.verify(payload.old_password, current_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Joriy parol noto'g'ri"
        )

    await check_password(payload.new_password1, payload.new_password2)

    if pwd_context.verify(payload.new_password1, current_user.password):
        raise HTTPException(
            status_code=400,
            detail="Yangi parol eski paroldan farq qilishi kerak"
        )

    current_user.password = pwd_context.hash(payload.new_password1)
    db.add(current_user)
    await db.commit()

    return {"detail": "Parol muvaffaqiyatli o'zgartirildi"}

@auth_router.post("/forgot-password", status_code=200)
async def forgot_password(
    payload: ForgotPasswordModel,
    db: AsyncSession = Depends(get_db),
) -> dict:
    user_input = payload.user_input

    if re.fullmatch(PHONE_REGEX, user_input):
        field = User.phone
    elif re.fullmatch(EMAIL_REGEX, user_input):
        field = User.email
    else:
        raise HTTPException(
            status_code=400,
            detail="Iltimos, telefon raqam yoki email kiriting!"
        )

    existing = await db.execute(select(User).where(field == user_input))
    user = existing.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi!")

    reset_token = create_reset_token(data={"sub": str(user.id)})

    # TODO: bu yerda emailga yoki SMS orqali reset_token yuboriladi
    # Hozircha demo uchun to'g'ridan-to'g'ri qaytaramiz
    # Productionda buni HECH QACHON responsega qo'shmang!

    return {
        "detail": "Parolni tiklash uchun kod yuborildi",
        "reset_token": reset_token  # faqat development uchun, keyin olib tashlanadi
    }

@auth_router.post("/reset-password", status_code=200)
async def reset_password(
    payload: ResetPasswordModel,
    db: AsyncSession = Depends(get_db),
) -> dict:
    try:
        token_data = decode_token(payload.reset_token, expected_type="reset")
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Reset token yaroqsiz yoki muddati tugagan"
        )

    user_id = token_data.get("sub")
    existing = await db.execute(select(User).where(User.id == user_id))
    user = existing.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    await check_password(payload.new_password1, payload.new_password2)

    user.password = pwd_context.hash(payload.new_password1)
    db.add(user)
    await db.commit()

    return {"detail": "Parol muvaffaqiyatli tiklandi"}

@auth_router.post("/change-password", status_code=200)
async def change_password(
    payload: ChangePasswordModel,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not pwd_context.verify(payload.old_password, current_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Joriy parol noto'g'ri"
        )

    await check_password(payload.new_password1, payload.new_password2)

    if pwd_context.verify(payload.new_password1, current_user.password):
        raise HTTPException(
            status_code=400,
            detail="Yangi parol eski paroldan farq qilishi kerak"
        )

    current_user.password = pwd_context.hash(payload.new_password1)
    db.add(current_user)
    await db.commit()

    return {"detail": "Parol muvaffaqiyatli o'zgartirildi"}


@auth_router.post("/forgot-password", status_code=200)
async def forgot_password(
    payload: ForgotPasswordModel,
    db: AsyncSession = Depends(get_db),
) -> dict:
    user_input = payload.user_input

    if re.fullmatch(PHONE_REGEX, user_input):
        field = User.phone
        method = "sms"
    elif re.fullmatch(EMAIL_REGEX, user_input):
        field = User.email
        method = "email"
    else:
        raise HTTPException(
            status_code=400,
            detail="Iltimos, telefon raqam yoki email kiriting!"
        )

    existing = await db.execute(select(User).where(field == user_input))
    user = existing.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi!")

    # 6 xonali kod generatsiya qilish
    reset_code = str(random.randint(100000, 999999))

    user.reset_code = reset_code
    user.reset_code_expires = datetime.now(ZoneInfo("Asia/Tashkent")) + timedelta(minutes=15)
    db.add(user)
    await db.commit()

    # Kodni yuborish
    if method == "email":
        await send_reset_email(user.email, reset_code)
    else:
        await send_reset_sms(user.phone, reset_code)

    return {"detail": f"Tasdiqlash kodi {method} orqali yuborildi"}

@auth_router.post("/reset-password", status_code=200)
async def reset_password(
    payload: ResetPasswordModel,
    db: AsyncSession = Depends(get_db),
) -> dict:
    if re.fullmatch(PHONE_REGEX, payload.user_input):
        field = User.phone
    elif re.fullmatch(EMAIL_REGEX, payload.user_input):
        field = User.email
    else:
        raise HTTPException(status_code=400, detail="Email yoki telefon kiriting")

    existing = await db.execute(select(User).where(field == payload.user_input))
    user = existing.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    if user.reset_code != payload.reset_code:
        raise HTTPException(status_code=400, detail="Kod noto'g'ri")

    if user.reset_code_expires is None or datetime.now(ZoneInfo("Asia/Tashkent")) > user.reset_code_expires:
        raise HTTPException(status_code=400, detail="Kod muddati tugagan")

    await check_password(payload.new_password1, payload.new_password2)

    user.password = pwd_context.hash(payload.new_password1)
    user.reset_code = None
    user.reset_code_expires = None
    db.add(user)
    await db.commit()

    return {"detail": "Parol muvaffaqiyatli tiklandi"}