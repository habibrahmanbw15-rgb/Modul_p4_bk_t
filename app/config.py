import os
from datetime import timedelta


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:@localhost:3306/connect_barang'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Konfigurasi Keamanan JWT (Pertemuan 11) — Wajib minimal 32 karakter pada produksi
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'stikom-bwi-super-secret-jwt-key-2026-min32chars')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)