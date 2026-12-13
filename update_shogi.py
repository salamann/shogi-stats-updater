#!/usr/bin/env python3
"""将棋ウォーズの公開プロフィールを実ブラウザ(Playwright)で読み取り、
Googleスプレッドシート「将棋ウォーズ」の shogi シートに書き戻す。

必要な環境変数:
  GOOGLE_SERVICE_ACCOUNT_JSON  サービスアカウント鍵JSONの中身
  SPREADSHEET_ID               対象スプレッドシートID（省略時は既定値）
"""
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright
from google.oauth2 import service_account
from googleapiclient.discovery import build

USERS = [
    "salamann", "salamann2", "salamann3", "salamann4", "salamann5",
    "harukaze99", "haru_ogawa", "HKO2", "HKO3",
]
MODES = ["10分", "3分", "10秒", "スプリント", "詰めバト"]
SPREADSHEET_ID = os.environ.get(
    "SPREADSHEET_ID", "1YnYEZHwdtABqWSMLhcoib5PNSnMv2C6yORVUpEoyHxc"
)

# プロフィール本文から「10分 1級 達成率 53.6%」形式を拾う
MODE_RE = {
    mode: re.compile(
        re.escape(mode) + r"\s+(\S+?[級段])\s+達成率\s*([\d.]+)\s*%"
    )
    for mode in MODES
}
DAILY_RE = re.compile(r"デイリー勝数\s*(\d+勝\d+敗)")


def fetch_user(page, user):
    url = f"https://shogiwars.heroz.jp/users/mypage/{user}"
    page.goto(url, wait_until="networkidle", timeout=60_000)
    # ブラウザ確認ページが出た場合はJS実行後に自動で再読み込みされる
    page.wait_for_timeout(2_000)
    text = page.inner_text("body")
    if "達成率" not in text:
        page.reload(wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(2_000)
        text = page.inner_text("body")
    rows = []
    daily_match = DAILY_RE.search(text)
    daily = daily_match.group(1) if daily_match else ""
    for i, mode in enumerate(MODES):
        m = MODE_RE[mode].search(text)
        if not m:
            raise RuntimeError(f"{user} {mode} が読み取れませんでした")
        rank, rate = m.group(1), float(m.group(2)) / 100
        rows.append([user, mode, rank, rate, "", daily if i == 1 else ""])
    return rows


def main():
    all_rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(locale="ja-JP")
        for user in USERS:
            rows = fetch_user(page, user)
            all_rows.extend(rows)
            print(user, "OK")
        browser.close()

    creds = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
    )
    sheets = build("sheets", "v4", credentials=creds)
    sheets.spreadsheets().values().update(
        spreadsheetId=SPREADSHEET_ID,
        range="shogi!A2:F46",
        valueInputOption="RAW",
        body={"values": all_rows},
    ).execute()
    print(f"{len(all_rows)}行を書き込みました")


if __name__ == "__main__":
    sys.exit(main())
