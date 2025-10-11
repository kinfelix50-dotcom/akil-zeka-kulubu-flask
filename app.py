# app.py
import sys
import os
import sqlite3
from flask import Flask, render_template, redirect, url_for # <-- redirect ve url_for eklendi

# =========================================================================
# PROJE DİZİNİNİ AYARLAMA VE DİZİN KONTROLÜ
# =========================================================================

# DİKKAT: 'project_dir' burada tanımlanmalıdır. 
# Pydroid3 gibi bir ortamda çalışıyorsanız, bu yolu projenizin ana klasörüne ayarlayın.
# Eğer normal bir bilgisayarda (PC) çalışıyorsanız ve 'app.py' ana dizinde ise, "." kullanabilirsiniz.

# ÖRNEK TANIMLAMA:
project_dir = os.path.dirname(os.path.abspath(__file__)) 
# Bu satır, 'app.py' dosyasının bulunduğu dizini 'project_dir' olarak ayarlar.

if project_dir not in sys.path:
    sys.path.append(project_dir)
os.chdir(project_dir)

# Dizini ve dosyaları kontrol et (Hata ayıklama için faydalı)
print("Geçerli çalışma dizini:", os.getcwd())
print("Dizin içeriği:", os.listdir('.'))
print("Python yolları:", sys.path)
print("database.py mevcut mu:", os.path.exists('database.py'))

# =========================================================================
# BLUEPRINTS VE VERİTABANI İŞLEMLERİ
# =========================================================================

# Bu içe aktarmaların düzgün çalışması için 
# 'admin', 'parent', 'teacher' klasörlerinin ve 'database.py' dosyasının 
# 'project_dir' içinde bulunduğundan emin olun.
try:
    from admin.app import admin_bp
    from parent.app import parent_bp
    from teacher.app import teacher_bp
    from database import init_all_dbs
except ImportError as e:
    print(f"HATA: Modül içe aktarılamadı: {e}")
    # Gerekirse buradan programı sonlandırabilirsiniz.

app = Flask(__name__)
app.secret_key = 'supersecretkey123'

# =========================================================================
# ROUTE TANIMLAMALARI
# =========================================================================

@app.route('/')
def home():
    """Ana sayfayı (login.html) gösterir."""
    return render_template('login.html')

@app.route('/veli_giris')
def veli_giris():
    """'parent' Blueprint'i içindeki 'veli_giris' fonksiyonuna yönlendirir."""
    # Varsayım: 'parent.app' dosyasında 'veli_giris' adlı bir route/fonksiyon var.
    return redirect(url_for('parent.veli_giris'))

# Sizin kodunuzdaki 'home_redirect' route'u mantıksızdı, 'home' route'u zaten ana sayfa.
# Eğer başka bir amaçla kullanılıyorsa, onu koruyun. Amaç login.html'e yönlendirmek ise:
@app.route('/login')
def login_redirect():
    """Kullanıcıyı ana login sayfasına (home route) yönlendirir."""
    return redirect(url_for('home'))

# =========================================================================
# BLUEPRINT KAYITLARI VE BAŞLANGIÇ İŞLEMLERİ
# =========================================================================

app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(parent_bp, url_prefix='/parent')
app.register_blueprint(teacher_bp, url_prefix='/teacher')

# Veritabanlarını başlat
init_all_dbs()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
