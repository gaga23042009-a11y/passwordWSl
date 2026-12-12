import secrets
import string
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import redis

app = FastAPI()
cache = redis.Redis(host='db_cache', port=6379, decode_responses=True)

def create_password(length: int = 12) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

@app.get("/", response_class=HTMLResponse)
def index(len: int = 12):
    new_pass = create_password(len)
    cache.lpush("history", new_pass)
    cache.ltrim("history", 0, 4)
    recent = cache.lrange("history", 0, 4)
    
    history_html = "".join(f"<li><code>{p}</code></li>" for p in recent)
    return f"""
    <html>
        <body style="font-family: sans-serif; padding: 20px;">
            <h2>Генератор надёжных паролей</h2>
            <p>Ваш новый пароль: <b style="font-size: 1.3em; color: green;">{new_pass}</b></p>
            <p><a href="/?len=12">Сгенерировать (12 симв.)</a> | <a href="/?len=16">Сгенерировать (16 симв.)</a></p>
            <h3>Последние 5 паролей (из Redis):</h3>
            <ul>{history_html}</ul>
        </body>
    </html>
    """
