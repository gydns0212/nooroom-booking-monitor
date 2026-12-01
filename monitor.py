import json
import os
import sys
from pathlib import Path
from datetime import datetime, timezone

import requests
from playwright.sync_api import sync_playwright

BOOKING_URL = "https://m.booking.naver.com/booking/13/bizes/1523139?theme=place&entry=pll&lang=ko"
TARGET_TEXT = "컨설팅 예약"
STATE_FILE = Path("state.json")

def send_telegram(message: str) -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data={"chat_id": chat_id, "text": message, "disable_web_page_preview": True},
        timeout=20,
    )
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error: {result}")

def read_state() -> dict:
    if not STATE_FILE.exists():
        return {"consulting_reservation_present": False}
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))

def main() -> None:
    old_state = read_state()
    old_present = bool(old_state.get("consulting_reservation_present", False))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            locale="ko-KR",
            viewport={"width": 390, "height": 844},
            user_agent=(
                "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
                "Mobile/15E148 Safari/604.1"
            ),
        )
        try:
            page.goto(BOOKING_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(7000)
            body_text = page.locator("body").inner_text(timeout=15000)

            # 페이지 로딩 실패/차단을 '항목 없음'으로 오인하지 않도록 기본 문구 확인
            if "노오 룸" not in body_text or "예약" not in body_text:
                page.screenshot(path="monitor_error.png", full_page=True)
                raise RuntimeError(
                    "네이버 예약 페이지의 정상 로딩을 확인하지 못했습니다. "
                    "GitHub Actions 실행 로그와 monitor_error.png를 확인하세요."
                )

            present = TARGET_TEXT in body_text
        finally:
            browser.close()

    if present and not old_present:
        send_telegram(
            "🔔 노오룸 컨설팅 예약 오픈 감지!\n\n"
            "'컨설팅 예약' 항목이 네이버 예약 페이지에 새로 나타났습니다.\n"
            "지금 예약 페이지를 확인해 보세요:\n"
            f"{BOOKING_URL}"
        )
        print("NEW ITEM FOUND — Telegram notification sent.")
    elif present and old_present:
        print("Item is still present. No duplicate notification.")
    elif not present and old_present:
        print("Item disappeared. Resetting state for a future re-opening.")
    else:
        print("Item not found. Monitoring continues.")

    if present != old_present:
        STATE_FILE.write_text(
            json.dumps(
                {
                    "consulting_reservation_present": present,
                    "last_changed_utc": datetime.now(timezone.utc).isoformat(),
                },
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"MONITOR ERROR: {exc}", file=sys.stderr)
        raise
