# Personal AI Assistant & Automation Gateway

Anthropic Claude API üzerine kurulu, kişisel kullanım için geliştirilmiş çok dilli bir yapay zeka asistanı. Gradio ile hazırlanmış özel bir arayüzü, SQLite üzerinde kalıcı sohbet geçmişi ve Telegram entegrasyonu ile gerçek zamanlı bildirimleri barındırır.

**Geliştirici:** [Atai Beisheev](https://github.com/Atai04)

---

## Özellikler

- 🤖 **Claude API entegrasyonu** — çok turlu, bağlamı koruyan sohbet
- 🌍 **Çok dilli yanıt desteği** — Türkçe, İngilizce, Rusça, Kırgızca arasında seçim yapılabilir arayüz
- 💬 **Kalıcı sohbet geçmişi** — SQLite veritabanında oturum bazlı kayıt (`chat_history.db`)
- 📲 **Telegram bildirimleri** — her yeni mesajda anlık bildirim
- 🎨 **Özel görsel kimlik** — koyu tema, amber/camgöbeği vurgu renkleri, animasyonlu binary arka plan, embedded sistemler temalı tasarım dili
- 🆕 **Oturum yönetimi** — tek tıkla yeni sohbet başlatma, oturumlar veritabanında birbirinden izole
- 📱 **Mobil uyumlu arayüz**

## Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| LLM | Anthropic Claude API (`claude-haiku-4-5`) |
| Arayüz | Gradio 6.x (özel tema + CSS) |
| Veritabanı | SQLite |
| Bildirimler | Telegram Bot API |
| Dil | Python 3.12 |

## Kurulum

```bash
git clone https://github.com/Atai04/personal-ai-chatbot.git
cd personal-ai-chatbot
pip install -r requirements.txt
```

`.env` dosyası oluştur:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

Çalıştır:

```bash
python3 app.py
```

Tarayıcıda `http://127.0.0.1:7860` adresini aç.

## Proje Yapısı

```
├── app.py              # Ana uygulama (Gradio arayüzü + Claude API mantığı)
├── bot_avatar.png       # Bot avatarı
├── user_avatar.png      # Kullanıcı avatarı
├── favicon.png           # Tarayıcı sekmesi ikonu
├── requirements.txt      # Python bağımlılıkları
├── .env                  # API anahtarları (repoya dahil edilmez)
└── chat_history.db       # SQLite veritabanı (çalışma zamanında oluşur)
```

## Yol Haritası

- [ ] Gerçek zamanlı (token bazlı) streaming yanıt
- [ ] Hugging Face Spaces üzerinde canlı demo
- [ ] Basit kullanım istatistikleri paneli

## Lisans

MIT
