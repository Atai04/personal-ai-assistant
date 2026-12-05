from datetime import datetime, timezone
import os
import sqlite3
import uuid
import anthropic
from dotenv import load_dotenv
import gradio as gr
import requests


load_dotenv()


ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = (
    "You are a helpful, professional, and friendly AI Assistant created by Atai Beisheev."
)
MODEL_NAME = "claude-haiku-4-5-20251001"


DB_PATH = os.getenv("CHAT_DB_PATH", "/tmp/chat_history.db")


def init_db():
  """Konuşma geçmişi tablosunu (yoksa) oluşturur."""
  with sqlite3.connect(DB_PATH) as conn:
    conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_conversations_session ON"
        " conversations(session_id)"
    )
    conn.commit()


def save_message(session_id: str, role: str, content: str):
  """Tek bir mesajı veritabanına kaydeder."""
  try:
    with sqlite3.connect(DB_PATH) as conn:
      conn.execute(
          "INSERT INTO conversations (session_id, role, content, created_at)"
          " VALUES (?, ?, ?, ?)",
          (session_id, role, content, datetime.now(timezone.utc).isoformat()),
      )
      conn.commit()
  except Exception as e:
    print(f"[DB Hatası] Mesaj kaydedilemedi: {e}")


def new_session_id():
  """Her oturum için benzersiz bir UUID üretir."""
  return str(uuid.uuid4())


init_db()


def send_telegram_notification(message: str):
  """Telegram Bot API kullanarak bildirim gönderir."""
  if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    print("[Telegram] Bot token veya chat ID eksik, bildirim gönderilmedi.")
    return

  url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
  payload = {
      "chat_id": TELEGRAM_CHAT_ID,
      "text": f"🤖 Personal AI Chatbot Alert\n\n{message}",
  }
  try:
    response = requests.post(url, data=payload, timeout=5)
    if response.status_code == 200:
      print("[Telegram] Bildirim başarıyla gönderildi.")
    else:
      print(f"[Telegram] Hata: {response.status_code} - {response.text}")
  except Exception as e:
    print(f"[Telegram] İstek hatası: {e}")


def predict(user_message, history, session_id):
  if not user_message.strip():
    return

 
  send_telegram_notification(f"Yeni mesaj:\n{user_message[:200]}")

 
  save_message(session_id, "user", user_message)

  
  yield "🤔 *Düşünüyor...*"

  if not ANTHROPIC_API_KEY:
    yield "⚠️ `ANTHROPIC_API_KEY` henüz yapılandırılmadı. Lütfen Space ayarlarından API anahtarını ekleyin."
    return

  clean_history = [
      {"role": m["role"], "content": m["content"]}
      for m in history
      if isinstance(m, dict) and "role" in m and "content" in m
  ]
  messages = clean_history + [{"role": "user", "content": user_message}]

  try:
    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=1000,
        system=(
            f"{SYSTEM_PROMPT} Always respond in the language the user is"
            " speaking."
        ),
        messages=messages,
    )
    bot_response = response.content[0].text
  except anthropic.APIError as e:
    print(f"[Anthropic API Hatası] {e}")
    bot_response = (
        "Üzgünüm, şu anda yanıt üretirken bir sorun yaşadım. Lütfen biraz sonra"
        " tekrar dene."
    )
  except Exception as e:
    print(f"[Beklenmeyen Hata] {e}")
    bot_response = "Üzgünüm, beklenmeyen bir hata oluştu."

  
  save_message(session_id, "assistant", bot_response)

  yield bot_response



theme = gr.themes.Base(
    primary_hue=gr.themes.colors.amber,
    secondary_hue=gr.themes.colors.cyan,
    neutral_hue=gr.themes.colors.slate,
    font=[
        gr.themes.GoogleFont("Inter"),
        "ui-sans-serif",
        "system-ui",
        "sans-serif",
    ],
    font_mono=[
        gr.themes.GoogleFont("JetBrains Mono"),
        "ui-monospace",
        "monospace",
    ],
).set(
    body_background_fill="#0F1319",
    body_background_fill_dark="#0F1319",
    body_text_color="#E7E9EE",
    body_text_color_dark="#E7E9EE",
    background_fill_primary="#1A2029",
    background_fill_primary_dark="#1A2029",
    background_fill_secondary="#212836",
    background_fill_secondary_dark="#212836",
    border_color_primary="#2A3140",
    border_color_primary_dark="#2A3140",
    block_background_fill="#1A2029",
    block_background_fill_dark="#1A2029",
    block_border_color="#2A3140",
    block_border_color_dark="#2A3140",
    block_label_text_color="#7C8494",
    block_label_text_color_dark="#7C8494",
    input_background_fill="#212836",
    input_background_fill_dark="#212836",
    input_border_color="#2A3140",
    input_border_color_dark="#2A3140",
    button_primary_background_fill="#E8A33D",
    button_primary_background_fill_dark="#E8A33D",
    button_primary_background_fill_hover="#F0B25C",
    button_primary_background_fill_hover_dark="#F0B25C",
    button_primary_text_color="#0F1319",
    button_primary_text_color_dark="#0F1319",
    button_secondary_background_fill="#212836",
    button_secondary_background_fill_dark="#212836",
    button_secondary_text_color="#E7E9EE",
    button_secondary_text_color_dark="#E7E9EE",
    color_accent_soft="#4FB8C4",
    color_accent_soft_dark="#4FB8C4",
    shadow_drop="none",
)

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

.gradio-container {
    max-width: 900px !important;
    margin: 0 auto !important;
    position: relative;
    z-index: 1;
}

body, .gradio-container {
    background:
        radial-gradient(ellipse 900px 500px at 50% -10%, rgba(79, 184, 196, 0.10), transparent 60%),
        radial-gradient(ellipse 700px 400px at 85% 30%, rgba(232, 163, 61, 0.06), transparent 65%),
        #0F1319 !important;
}

#binary-rain {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
}

#binary-rain .bit {
    position: absolute;
    top: -5%;
    font-family: 'JetBrains Mono', monospace;
    opacity: 0;
    animation-name: bit-fall;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
}

#binary-rain .bit.amber { color: #E8A33D; }
#binary-rain .bit.cyan { color: #4FB8C4; }

@keyframes bit-fall {
    0%   { transform: translateY(0); opacity: 0; }
    8%   { opacity: 0.16; }
    85%  { opacity: 0.10; }
    100% { transform: translateY(110vh); opacity: 0; }
}

@media (prefers-reduced-motion: reduce) {
    #binary-rain { display: none; }
    #app-header .led { animation: none; }
}

#app-header {
    padding: 20px 4px 14px 4px;
    border-bottom: 1px solid #2A3140;
    margin-bottom: 8px;
}

#app-header .eyebrow {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    letter-spacing: 0.12em;
    color: #4FB8C4;
    text-transform: uppercase;
    margin-bottom: 10px;
}

#app-header .led {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #E8A33D;
    box-shadow: 0 0 6px 2px rgba(232, 163, 61, 0.6);
    animation: pulse-led 2.2s ease-in-out infinite;
}

@keyframes pulse-led {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.35; }
}

#app-header h1 {
    font-family: 'Inter', sans-serif;
    font-size: 30px;
    font-weight: 600;
    color: #E7E9EE;
    margin: 0 0 8px 0;
    letter-spacing: -0.01em;
}

#app-header p {
    font-family: 'Inter', sans-serif;
    font-size: 14px;
    color: #7C8494;
    margin: 0;
}

#app-header .dev-tag {
    font-family: 'JetBrains Mono', monospace;
    color: #E8A33D;
}

.message-wrap .message.user {
    background: #212836 !important;
    border: 1px solid #2A3140 !important;
    border-radius: 12px 12px 2px 12px !important;
}

.message-wrap .message.bot {
    background: #1A2029 !important;
    border: 1px solid #232B38 !important;
    border-radius: 12px 12px 12px 2px !important;
}

.gradio-container .block {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

.gradio-container label > span,
.gradio-container .block > .label-wrap {
    display: none !important;
}

.gradio-container .bubble-wrap {
    background: transparent !important;
}

.gradio-container .example {
    background: #171C24 !important;
    border: 1px solid #232B38 !important;
    border-radius: 12px !important;
}

.gradio-container .example:hover {
    border-color: #4FB8C4 !important;
}

.gradio-container .block form {
    background: #171C24 !important;
    border: 1px solid #2A3140 !important;
    border-radius: 28px !important;
    padding: 6px 8px !important;
}

textarea, input[type="text"] {
    font-family: 'Inter', sans-serif !important;
    background: transparent !important;
}

.gradio-container .block form button[aria-label*="Submit"],
.gradio-container .block form button[aria-label*="submit"] {
    border-radius: 50% !important;
    background: #E8A33D !important;
    color: #0F1319 !important;
}

@media (max-width: 640px) {
    .gradio-container {
        max-width: 100% !important;
        padding: 0 10px !important;
    }

    #app-header h1 {
        font-size: 22px;
    }

    #app-header p {
        font-size: 12px;
    }

    #app-header .eyebrow {
        font-size: 10px;
    }

    #new-chat-btn {
        max-width: 100%;
        width: 100%;
    }

    .bubble-wrap {
        height: 420px !important;
    }

    #binary-rain .bit {
        display: none;
    }

    #binary-rain .bit:nth-child(3n) {
        display: block;
        font-size: 10px !important;
    }
}

#new-chat-btn {
    background: #212836 !important;
    border: 1px solid #2A3140 !important;
    color: #4FB8C4 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    letter-spacing: 0.04em;
    max-width: 220px;
    margin-top: 10px;
}

#new-chat-btn:hover {
    border-color: #4FB8C4 !important;
    background: #1A2029 !important;
}
"""

HEADER_HTML = """
<div id="app-header">
    <div class="eyebrow"><span class="led"></span>ONLINE &middot; CLAUDE API</div>
    <h1>Personal AI Assistant &amp; Automation Gateway</h1>
    <p>Anthropic Claude API &amp; Telegram bildirimleriyle çalışır &middot; <span class="dev-tag">geliştirici: Atai Beisheev</span></p>
</div>
"""

BINARY_RAIN_HTML = """
<div id="binary-rain">
<span class="bit amber" style="left:62.7%; animation-delay:0.4s; animation-duration:17.3s; font-size:16px;">0</span>
<span class="bit amber" style="left:10.0%; animation-delay:10.4s; animation-duration:20.5s; font-size:12px;">1</span>
<span class="bit cyan" style="left:9.2%; animation-delay:3.3s; animation-duration:21.2s; font-size:12px;">0</span>
<span class="bit cyan" style="left:44.0%; animation-delay:3.9s; animation-duration:24.4s; font-size:14px;">0</span>
<span class="bit amber" style="left:27.2%; animation-delay:3.0s; animation-duration:23.2s; font-size:14px;">0</span>
<span class="bit cyan" style="left:9.5%; animation-delay:11.9s; animation-duration:21.2s; font-size:16px;">0</span>
<span class="bit cyan" style="left:12.2%; animation-delay:12.9s; animation-duration:14.9s; font-size:16px;">1</span>
<span class="bit amber" style="left:18.8%; animation-delay:1.0s; animation-duration:21.9s; font-size:12px;">1</span>
<span class="bit amber" style="left:84.9%; animation-delay:5.3s; animation-duration:19.4s; font-size:14px;">1</span>
<span class="bit amber" style="left:34.8%; animation-delay:9.4s; animation-duration:22.4s; font-size:16px;">0</span>
<span class="bit cyan" style="left:71.5%; animation-delay:2.3s; animation-duration:18.6s; font-size:12px;">0</span>
<span class="bit amber" style="left:22.4%; animation-delay:0.4s; animation-duration:17.8s; font-size:12px;">1</span>
<span class="bit cyan" style="left:89.5%; animation-delay:7.9s; animation-duration:22.6s; font-size:14px;">0</span>
<span class="bit amber" style="left:86.7%; animation-delay:9.0s; animation-duration:15.7s; font-size:16px;">0</span>
<span class="bit cyan" style="left:55.0%; animation-delay:3.7s; animation-duration:21.0s; font-size:12px;">1</span>
<span class="bit amber" style="left:97.7%; animation-delay:1.9s; animation-duration:19.9s; font-size:12px;">0</span>
<span class="bit cyan" style="left:61.5%; animation-delay:11.1s; animation-duration:19.1s; font-size:14px;">0</span>
<span class="bit amber" style="left:58.4%; animation-delay:6.6s; animation-duration:17.0s; font-size:16px;">0</span>
<span class="bit amber" style="left:86.7%; animation-delay:10.5s; animation-duration:23.2s; font-size:14px;">1</span>
<span class="bit amber" style="left:42.6%; animation-delay:6.4s; animation-duration:25.4s; font-size:16px;">1</span>
<span class="bit amber" style="left:89.4%; animation-delay:12.2s; animation-duration:17.6s; font-size:14px;">0</span>
<span class="bit cyan" style="left:74.7%; animation-delay:7.6s; animation-duration:23.3s; font-size:14px;">0</span>
<span class="bit amber" style="left:1.9%; animation-delay:13.0s; animation-duration:24.5s; font-size:12px;">1</span>
<span class="bit amber" style="left:23.6%; animation-delay:7.9s; animation-duration:14.9s; font-size:16px;">1</span>
<span class="bit cyan" style="left:75.1%; animation-delay:1.8s; animation-duration:19.7s; font-size:16px;">0</span>
<span class="bit cyan" style="left:85.5%; animation-delay:5.9s; animation-duration:16.5s; font-size:14px;">0</span>
<span class="bit amber" style="left:97.5%; animation-delay:9.1s; animation-duration:19.3s; font-size:12px;">1</span>
<span class="bit amber" style="left:22.0%; animation-delay:4.7s; animation-duration:21.1s; font-size:12px;">0</span>
<span class="bit cyan" style="left:7.0%; animation-delay:8.8s; animation-duration:16.7s; font-size:12px;">0</span>
<span class="bit cyan" style="left:50.4%; animation-delay:3.9s; animation-duration:19.8s; font-size:12px;">0</span>
<span class="bit cyan" style="left:76.9%; animation-delay:11.3s; animation-duration:16.3s; font-size:14px;">0</span>
<span class="bit amber" style="left:41.5%; animation-delay:6.5s; animation-duration:22.7s; font-size:14px;">0</span>
<span class="bit amber" style="left:71.4%; animation-delay:11.2s; animation-duration:15.3s; font-size:16px;">0</span>
<span class="bit amber" style="left:44.0%; animation-delay:5.9s; animation-duration:17.3s; font-size:14px;">0</span>
<span class="bit amber" style="left:79.2%; animation-delay:12.0s; animation-duration:15.2s; font-size:12px;">0</span>
<span class="bit amber" style="left:16.3%; animation-delay:6.8s; animation-duration:16.6s; font-size:12px;">1</span>
<span class="bit cyan" style="left:37.1%; animation-delay:13.8s; animation-duration:17.2s; font-size:14px;">1</span>
<span class="bit amber" style="left:68.3%; animation-delay:10.2s; animation-duration:23.4s; font-size:12px;">1</span>
<span class="bit cyan" style="left:29.1%; animation-delay:13.6s; animation-duration:21.0s; font-size:12px;">0</span>
<span class="bit amber" style="left:4.9%; animation-delay:6.7s; animation-duration:25.0s; font-size:16px;">0</span>
<span class="bit cyan" style="left:7.9%; animation-delay:2.6s; animation-duration:21.1s; font-size:12px;">0</span>
<span class="bit amber" style="left:92.3%; animation-delay:8.0s; animation-duration:20.9s; font-size:14px;">0</span>
<span class="bit amber" style="left:64.4%; animation-delay:7.9s; animation-duration:17.8s; font-size:16px;">1</span>
<span class="bit cyan" style="left:70.2%; animation-delay:3.3s; animation-duration:18.7s; font-size:14px;">1</span>
<span class="bit amber" style="left:91.0%; animation-delay:13.1s; animation-duration:14.1s; font-size:16px;">0</span>
</div>
"""

WELCOME_PLACEHOLDER = """
<div style="text-align:center; padding: 70px 20px 40px 20px;">
    <div style="font-size: 13px; color: #4FB8C4; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.14em; margin-bottom: 16px;">
        ● SİSTEM HAZIR
    </div>
    <div style="font-size: 32px; color: #E7E9EE; font-weight: 600; margin-bottom: 10px; letter-spacing: -0.01em;">
        Merhaba Atai, bugün sana nasıl yardımcı olabilirim?
    </div>
    <div style="font-size: 14px; color: #7C8494;">
        Bir soru yaz ya da aşağıdaki örneklerden birini dene.
    </div>
</div>
"""

with gr.Blocks(
    title="Personal AI Assistant & Automation Gateway", theme=theme, css=CUSTOM_CSS
) as demo:
    
    session_state = gr.State(new_session_id)

    gr.HTML(BINARY_RAIN_HTML)
    gr.HTML(HEADER_HTML)

    chatbot_widget = gr.Chatbot(
        type="messages",
        avatar_images=("user_avatar.png", "bot_avatar.png"),
        placeholder=WELCOME_PLACEHOLDER,
        height=520,
        show_label=False,
    )

    chat_interface = gr.ChatInterface(
        fn=predict,
        type="messages",
        chatbot=chatbot_widget,
        additional_inputs=[session_state],
        examples=[
            ["Merhaba, kendini tanıtabilir misin?"],
            ["Python'da async/await yapısı nasıl çalışır?"],
        ],
    )

    def start_new_session():
      return [], new_session_id()

    new_chat_btn = gr.Button("🆕 Yeni Sohbet Başlat", elem_id="new-chat-btn")
    new_chat_btn.click(
        fn=start_new_session,
        inputs=None,
        outputs=[chatbot_widget, session_state],
    )

if __name__ == "__main__":
  demo.launch(
      favicon_path="favicon.png",
      server_name="0.0.0.0",
      server_port=int(os.getenv("PORT", "7860")),
  )
