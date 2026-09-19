import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

media_router = APIRouter(
    prefix="/media",
    tags=["media"],
)

MEDIA_ROOT = "media"


@media_router.get("/{file_path:path}")
async def get_media(file_path: str):
    # Xavfsizlik: papkadan tashqariga chiqishning oldini olish (../ orqali)
    full_path = os.path.normpath(os.path.join(MEDIA_ROOT, file_path))

    if not full_path.startswith(os.path.abspath(MEDIA_ROOT)) and not full_path.startswith(MEDIA_ROOT):
        raise HTTPException(status_code=400, detail="Noto'g'ri fayl yo'li")

    if not os.path.isfile(full_path):
        raise HTTPException(status_code=404, detail="Fayl topilmadi")

    return FileResponse(full_path)