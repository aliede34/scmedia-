## FSL - Flask Sosyal Medya Uygulaması / Flask Social App(Turkish)

Modern UI (Tailwind + Material Icons), kimlik doğrulama, gönderi/yorum/beğeni, takip, arama, profil/ayarlar, WebRTC canlı yayın (ekran + mikrofon), Stripe ödemeleri, çok dil desteği (tr/en), güvenlik ve performans iyileştirmeleri ile hazır bir sosyal medya örneği.

### Hızlı Başlangıç (Windows / PowerShell)
```
python -m pip install --user -r requirements.txt
python app.py
```

### Hızlı Başlangıç (macOS/Linux)
```
pip3 install --user -r requirements.txt
python3 app.py
```

### Özellikler
- Kimlik: kayıt, giriş/çıkış, profil
- Akış: gönderi paylaşma (metin + görsel), yorum, beğeni, takip/çık
- Gönderi/yorum yönetimi: düzenle/sil
- Arama: @kullanıcı, #etiket ve metin
- Profil ve Ayarlar:
  - avatar, bio, kullanıcı adı
  - e‑posta / şifre değişimi
  - gizli hesap, tema (sistem/açık/koyu), dil (tr/en), e‑posta bildirimleri
  - kapak görseli, hesap silme
- Canlı yayın: WebRTC ile ekran + mikrofon yayını ve izleme (menüde gizli, `/live/` adresinde)
- Ödeme: Stripe Checkout ile premium satın alma (anahtar verildiğinde aktif)
- Güvenlik/Performans: CSRF, rate limit, sıkıştırma, basit cache, güvenlik başlıkları
- Analitik/Hata: Sentry (DSN verilince aktif)
- Responsive arayüz: Tailwind + Material Icons, mobil menü

### Ortam Değişkenleri (opsiyonel)
- `SECRET_KEY` (varsayılan: dev)
- `DATABASE_URL` (varsayılan: SQLite `app.db`)
- `STRIPE_SECRET_KEY` (ödeme için gerekli)
- `SENTRY_DSN` (hata izleme)

Windows PowerShell örnek:
```
$env:SECRET_KEY = "değiştir"; $env:STRIPE_SECRET_KEY = "sk_test_..."; python app.py
```

### Dizin Yapısı (özet)
```
app/
  auth/          # kimlik + hesap ayarları
  main/          # akış, profil, arama
  live/          # WebRTC sinyalleşme + sayfalar
  payments/      # Stripe Checkout akışı
  templates/     # Jinja şablonları
  static/        # css/js ve uploads
  models.py      # SQLAlchemy modelleri
app.py           # giriş (+ Socket.IO)
config.py        # temel ayarlar
requirements.txt
```

### Notlar
- Rate limit uyarısı dev ortamda normaldir. Prod’da Redis gibi bir backend tanımlayın.
- Canlı yayın menüde gizli; doğrudan `http://127.0.0.1:5000/live/` ile erişebilirsiniz.
- Prod için `gunicorn` + `gevent` önerilir; Stripe/Sentry için ilgili ortam değişkenlerini veriniz.

### Render Deploy (Türkçe)
1) Bu depoyu Render’a bağlayın.
2) `render.yaml` otomatik algılanır. Bölge/plan seçin.
3) Start command ve env değişkenleri dosyada hazır. Gerekirse `STRIPE_SECRET_KEY`, `SENTRY_DSN` ekleyin.
4) WebSocket desteği için Worker: Gevent WebSocket (ayarlı).

Sorun olursa Logs’tan bakın; SQLite dev için uygundur. Prod’da kalıcı depolama veya Postgres seçin.

---

## FSL - Flask Social App (English)

Starter social network built with Flask featuring modern UI (Tailwind + Material Icons), auth, posts/comments/likes, follow system, search, profile/settings, WebRTC live streaming (screen + mic), Stripe payments, i18n (tr/en), security and perf add‑ons.

### Quick Start (Windows / PowerShell)
```
python -m pip install --user -r requirements.txt
python app.py
```

### Quick Start (macOS/Linux)
```
pip3 install --user -r requirements.txt
python3 app.py
```

### Features
- Auth: signup, login/logout, profile
- Feed: create posts (text + image), comments, likes, follow/unfollow
- Manage: edit/delete posts, delete comments
- Search: @user, #hashtag, full‑text
- Profile & Settings:
  - avatar, bio, username
  - change email/password
  - private account, theme (system/light/dark), locale (tr/en), email notifications
  - cover image, delete account
- Live: WebRTC screen + microphone broadcasting and watching (hidden in menu, available at `/live/`)
- Payments: Stripe Checkout (when keys provided)
- Security/Perf: CSRF, rate limiting, compression, simple cache, security headers
- Analytics/Errors: Sentry (when DSN provided)
- Responsive UI: Tailwind + Material Icons, mobile menu

### Environment Variables (optional)
- `SECRET_KEY` (default: dev)
- `DATABASE_URL` (default: SQLite `app.db`)
- `STRIPE_SECRET_KEY` (required for payments)
- `SENTRY_DSN` (error tracking)

PowerShell example:
```
$env:SECRET_KEY = "change-me"; $env:STRIPE_SECRET_KEY = "sk_test_..."; python app.py
```

### Project Structure (overview)
```
app/
  auth/          # auth + account settings
  main/          # feed, profile, search
  live/          # WebRTC signaling + pages
  payments/      # Stripe Checkout flow
  templates/     # Jinja templates
  static/        # css/js and uploads
  models.py      # SQLAlchemy models
app.py           # entrypoint (+ Socket.IO)
config.py        # base config
requirements.txt
```

### Notes
- The rate limiting warning is expected in dev. Configure Redis storage for production.
- Live streaming is hidden in the menu; open `http://127.0.0.1:5000/live/` directly.
- For production prefer `gunicorn` with `gevent`; set required env vars for Stripe/Sentry.

### Render Deploy (English)
1) Connect this repo to Render.
2) `render.yaml` is auto‑detected. Choose region/plan.
3) Start command and env vars are preconfigured. Add `STRIPE_SECRET_KEY`, `SENTRY_DSN` if needed.
4) WebSocket support via Gevent WebSocket worker is configured.

If you need persistent storage, use Render Disk or Postgres instead of SQLite.


