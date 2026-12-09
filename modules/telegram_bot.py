import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from logger import get_logger

logger = get_logger(__name__)

import os
import logging

def send_telegram_message(text: str, **kwargs) -> bool:
    # 透過環境變數控制是否啟用 Telegram（預設可設為 false 徹底停用）
    if os.getenv("TELEGRAM_ENABLED", "false").lower() != "true":
        logging.info("TELEGRAM_ENABLED 未開啟，略過 Telegram 發送。")
        return False

    try:
        # ... 你原本發送 Telegram API 的程式碼 ...
        return True
    except Exception as e:
        # 就算被封鎖、Token 失效或網路逾時，也只記警告，絕不中斷主程式
        logging.warning(f"Telegram 發送失敗（已隔離，不影響後續寄信）: {e}")
        return False
        
def send_to_telegram(message):
    """
    將生成的草稿傳送到 Telegram 進行人工審核
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.error("Telegram credentials are not set.")
        return False
        
    logger.info("Sending message to Telegram Bot...")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    # Telegram 限制單則訊息最長 4096 字元，稍微做個截斷保護
    safe_message = message[:4000]
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": f"🚀 【每日資訊彙整成功！】\n\n{safe_message}",
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info("Successfully sent to Telegram!")
        return True
    except requests.RequestException as e:
        error_msg = f"Failed to send message to Telegram: {e}"
        if hasattr(e, 'response') and e.response is not None:
            error_msg += f" - Response: {e.response.text}"
        logger.error(error_msg)
        return False


def send_automation_alert(message):
    """Send a concise automation failure/retry notice without implying success."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.error("Telegram credentials are not set; unable to send automation alert.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": f"⚠️【自動化流程通知】\n\n{message[:3500]}",
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info("Automation alert sent to Telegram.")
        return True
    except requests.RequestException as e:
        logger.error(f"Failed to send automation alert to Telegram: {e}")
        return False
