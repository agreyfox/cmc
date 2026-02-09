import os
import json
import urllib.request
import urllib.parse

# 全局代理配置
HTTP_PROXY = "http://127.0.0.1:51809"
HTTPS_PROXY = "http://127.0.0.1:51809"
NO_PROXY = "localhost,127.0.0.1"


def apply_proxy_env():
    """统一设置代理环境变量"""
    os.environ["http_proxy"] = HTTP_PROXY
    os.environ["https_proxy"] = HTTPS_PROXY
    os.environ["HTTP_PROXY"] = HTTP_PROXY
    os.environ["HTTPS_PROXY"] = HTTPS_PROXY
    os.environ["NO_PROXY"] = NO_PROXY


# Telegram 通知（可选）
TELEGRAM_BOT_TOKEN = os.environ.get("SC_TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("SC_TELEGRAM_CHAT_ID", "")


def send_telegram_message(text: str) -> bool:
    """发送 Telegram 消息（需要配置 SC_TELEGRAM_BOT_TOKEN / SC_TELEGRAM_CHAT_ID）"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": TELEGRAM_CHAT_ID, "text": text}).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception:
        return False
