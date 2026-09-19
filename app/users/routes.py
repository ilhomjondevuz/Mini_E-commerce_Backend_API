import os
import re

from fastapi import APIRouter, Form, File, UploadFile, HTTPException, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext
from starlette import status

from app.core.jwt_tokens import get_current_user
from app.core.security import create_access_token, create_refresh_token
from .models import UserRole, User, AuthType
from app.db.database import get_db
from .schemas import LoginModel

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
    email_or_phone: str | None = Form(None),
    fullname: str | None = Form(None),
    bio: str | None = Form(None),
    role: UserRole = Form(),
    password1: str = Form(min_length=8, max_length=200),
    password2: str = Form(min_length=8, max_length=200),
    avatar: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
):
    await check_password(password1, password2)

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