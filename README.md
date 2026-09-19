# E-Commerce API (FastAPI)

FastAPI asosida qurilgan e-commerce backend API. Mahsulotlar, foydalanuvchilar, savatcha, buyurtmalar va to'lovlarni boshqarish uchun REST API taqdim etadi.

## 🚀 Xususiyatlar

- 🔐 Foydalanuvchi ro'yxatdan o'tishi va autentifikatsiya (JWT)
- 🛍️ Mahsulotlarni boshqarish (CRUD)
- 🗂️ Kategoriyalar
- 🛒 Savatcha (cart) funksionalligi
- 📦 Buyurtmalarni boshqarish
- 💳 To'lov integratsiyasi (Stripe)
- 📄 Avtomatik API dokumentatsiya (Swagger / ReDoc)
- 🗄️ PostgreSQL + SQLAlchemy ORM
- 🔄 Alembic orqali migratsiyalar

## 🧰 Texnologiyalar

| Texnologiya | Vazifasi |
|---|---|
| FastAPI | Backend framework |
| MySQL | Ma'lumotlar bazasi |
| SQLAlchemy | ORM |
| Alembic | Migratsiyalar |
| Pydantic | Validatsiya / sxemalar |
| Uvicorn | ASGI server |
| JWT (python-jose) | Autentifikatsiya |
| Docker | Konteynerizatsiya |

## 📁 Loyiha strukturasi

```
.
├── app/
│   ├── main.py              # Ilova kirish nuqtasi
│   ├── core/                # Konfiguratsiya, xavfsizlik sozlamalari
│   ├── models/               # SQLAlchemy modellari
│   ├── schemas/               # Pydantic sxemalari
│   ├── routers/                # API endpointlar (products, users, orders...)
│   ├── crud/                   # Ma'lumotlar bazasi bilan ishlash funksiyalari
│   ├── services/                # Biznes-logika (to'lov, buyurtma jarayoni)
│   └── db/                      # Database session va bog'lanish
├── alembic/                  # Migratsiya fayllari
├── static/                   # Statik fayllar (rasmlar va h.k.)
├── tests/                    # Testlar
├── .env.example
├── requirements.txt
├── docker-compose.yml
└── README.md
```

## ⚙️ O'rnatish

### 1. Repozitoriyani klonlash

```bash
git clone https://github.com/username/ecommerce-api.git
cd ecommerce-api
```

### 2. Virtual muhit yaratish

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Kerakli kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 4. `.env` faylini sozlash

`.env.example` faylidan nusxa oling va qiymatlarni to'ldiring:

```bash
cp .env.example .env
```

```env
DATABASE_URL=postgresql://user:password@localhost:5432/ecommerce_db
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
STRIPE_SECRET_KEY=sk_test_xxx
```

### 5. Ma'lumotlar bazasi migratsiyasi

```bash
alembic upgrade head
```

### 6. Serverni ishga tushirish

```bash
uvicorn app.main:app --reload
```

Server manzili: `http://127.0.0.1:8000`

## 📖 API Dokumentatsiya

Server ishga tushgandan so'ng quyidagi manzillarda avtomatik dokumentatsiyani ko'rishingiz mumkin:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## 🐳 Docker orqali ishga tushirish

```bash
docker-compose up --build
```

## 🧪 Testlarni ishga tushirish

```bash
pytest
```

## 📌 Asosiy API endpointlari

| Metod | Endpoint | Tavsif |
|---|---|---|
| POST | `/auth/register` | Ro'yxatdan o'tish |
| POST | `/auth/login` | Tizimga kirish |
| GET | `/products` | Barcha mahsulotlar |
| GET | `/products/{id}` | Bitta mahsulot |
| POST | `/products` | Mahsulot qo'shish (admin) |
| GET | `/cart` | Savatchani ko'rish |
| POST | `/cart/add` | Savatchaga qo'shish |
| POST | `/orders` | Buyurtma yaratish |
| GET | `/orders/{id}` | Buyurtmani ko'rish |

## 🤝 Hissa qo'shish

1. Repozitoriyani fork qiling
2. Yangi branch yarating (`git checkout -b feature/yangi-funksiya`)
3. O'zgarishlarni commit qiling (`git commit -m "Yangi funksiya qo'shildi"`)
4. Branch'ni push qiling (`git push origin feature/yangi-funksiya`)
5. Pull Request oching

## 📄 Litsenziya

Bu loyiha [MIT License](LICENSE) asosida tarqatiladi.
