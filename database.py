# database.py
import sqlite3
from werkzeug.security import generate_password_hash

DB_NAME = 'ogrenci_kayit.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # ÖĞRENCİLER TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS ogrenciler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ad_soyad TEXT NOT NULL,
        veli_ad_soyad TEXT NOT NULL,
        telefon TEXT NOT NULL UNIQUE,
        veli_telefon TEXT,
        veli_email TEXT,
        adres TEXT,
        sehir TEXT,
        kayit_tarihi TEXT NOT NULL,
        kurs_adi TEXT NOT NULL,
        kurs_ucreti REAL NOT NULL,
        odeme_durumu REAL DEFAULT 0.0,
        tc_kimlik TEXT NOT NULL UNIQUE,
        veli_sifre TEXT NOT NULL
    )''')

    # KULLANICILAR TABLOSU (YÖNETİCİ/ÖĞRETMEN)
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        kurs_sorumluluklari TEXT DEFAULT '[]'
    )''')

    # DEVAM TAKİP TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS devam_takip (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ogrenci_id INTEGER,
        ders_tarihi TEXT NOT NULL,
        durum TEXT NOT NULL,
        FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id)
    )''')

    # DEVAMSIZLIK TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS devamsizlik (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ogrenci_id INTEGER,
        tarih TEXT NOT NULL,
        aciklama TEXT,
        kaydeden_kullanici TEXT NOT NULL,
        FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id),
        UNIQUE(ogrenci_id, tarih)
    )''')

    # GELİŞİM NOTLARI TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS gelisim_notlari (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ogrenci_id INTEGER,
        tarih TEXT NOT NULL,
        oyun_adi TEXT NOT NULL,
        puan INTEGER,
        ogretmen_notu TEXT,
        FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id)
    )''')

    # FİNANSAL İŞLEMLER TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS finansal_islemler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ogrenci_id INTEGER,
        tarih TEXT NOT NULL,
        islem_miktari REAL NOT NULL,
        tip TEXT NOT NULL,
        aciklama TEXT,
        FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id)
    )''')

    # BİLDİRİM ŞABLONLARI TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS bildirim_sablonlari (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isim TEXT NOT NULL UNIQUE,
        tip TEXT NOT NULL,
        baslik TEXT,
        icerik TEXT NOT NULL
    )''')

    # BİLDİRİMLER TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS bildirimler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ogrenci_id INTEGER,
        tarih TEXT NOT NULL,
        baslik TEXT NOT NULL,
        icerik TEXT NOT NULL,
        gonderen_id INTEGER,
        FOREIGN KEY (ogrenci_id) REFERENCES ogrenciler(id),
        FOREIGN KEY (gonderen_id) REFERENCES users(id)
    )''')

    # AYARLAR TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS ayarlar (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        varsayilan_sistem_adi TEXT NOT NULL,
        varsayilan_kurs_ucreti REAL NOT NULL,
        varsayilan_sehir TEXT
    )''')

    # İŞLEM GEÇMİŞİ (LOGS) TABLOSU
    cursor.execute('''CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tarih_saat TEXT NOT NULL,
        kullanici_id INTEGER,
        kullanici_adi TEXT NOT NULL,
        islem_tipi TEXT NOT NULL,
        detay TEXT NOT NULL
    )''')

    # Varsayılan ayarları ekle
    cursor.execute('INSERT OR IGNORE INTO ayarlar (id, varsayilan_sistem_adi, varsayilan_kurs_ucreti, varsayilan_sehir) VALUES (?, ?, ?, ?)',
                   (1, 'Akıl Oyunları Kayıt Sistemi', 1000.00, 'İstanbul'))

    # Varsayılan kullanıcıları ekle (sadece tablo boşsa)
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_pass = generate_password_hash('admin123')
        teacher_pass = generate_password_hash('teacher123')
        cursor.execute("INSERT INTO users (username, password, role, kurs_sorumluluklari) VALUES (?, ?, ?, ?)",
                       ('admin', admin_pass, 'admin', '["TUMU"]'))
        cursor.execute("INSERT INTO users (username, password, role, kurs_sorumluluklari) VALUES (?, ?, ?, ?)",
                       ('ogretmen', teacher_pass, 'teacher', '[]'))

    conn.commit()
    conn.close()

def init_all_dbs():
    init_db()

if __name__ == '__main__':
    init_all_dbs()
    print("Veritabanı (ogrenci_kayit.db) başarıyla oluşturuldu/güncellendi.")