from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
from environs import Env

env = Env()
env.read_env()

ESKIZ_BASE_URL = "https://notify.eskiz.uz/api"
ESKIZ_EMAIL = env.str("ESKIZ_EMAIL")
ESKIZ_PASSWORD = env.str("ESKIZ_PASSWORD")

_token_cache = {"token": None, "expires_at": None}


async def get_eskiz_token() -> str:
    now = datetime.now(ZoneInfo("Asia/Tashkent"))

    if _token_cache["token"] and _token_cache["expires_at"] and now < _token_cache["expires_at"]:
        return _token_cache["token"]

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{ESKIZ_BASE_URL}/auth/login",
            data={"email": ESKIZ_EMAIL, "password": ESKIZ_PASSWORD}
        )
        response.raise_for_status()
        data = response.json()
        token = data["data"]["token"]

        _token_cache["token"] = token
        _token_cache["expires_at"] = now + timedelta(days=29)
        return token


async def send_reset_sms(phone: str, reset_code: str):
    token = await get_eskiz_token()

    clean_phone = phone.replace("+", "")

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{ESKIZ_BASE_URL}/message/sms/send",
            headers={"Authorization": f"Bearer {token}"},
            data={
                "mobile_phone": clean_phone,
                "message": f"Parolni tiklash kodi: {reset_code}",
                "from": "4546",
            }
        )
        response.raise_for_status()
        return response.json()