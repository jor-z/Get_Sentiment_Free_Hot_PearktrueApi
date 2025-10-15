import os
import random
import time
from datetime import datetime
import requests
from email.message import EmailMessage
import smtplib

API_URL = os.environ.get("DAILYHOT_API_URL", "https://api.pearktrue.cn/api/dailyhot")
CATEGORIES = [
    "哔哩哔哩",
    "百度",
    "知乎",
    "百度贴吧",
    "少数派",
    "IT之家",
    "澎湃新闻",
    "今日头条",
    "微博热搜",
    "36氪",
    "稀土掘金",
    "腾讯新闻",
]


def fetch_category(category: str, timeout: int = 15):
    try:
        resp = requests.get(API_URL, params={"title": category}, timeout=timeout)
        if resp.status_code != 200:
            return []
        j = resp.json()
        data = j.get("data") or []
        cleaned = []
        for item in data:
            title = (item.get("title") or "").strip()
            desc = (item.get("desc") or "").strip()
            if not title and not desc:
                continue
            cleaned.append({"title": title, "desc": desc})
        return cleaned
    except Exception:
        return []


def build_text(combined: dict, started_at: datetime, finished_at: datetime) -> str:
    lines = []
    lines.append(f"每日热点聚合 {datetime.now().strftime('%Y-%m-%d')}")
    lines.append(
        f"开始: {started_at.strftime('%Y-%m-%d %H:%M:%S')} 结束: {finished_at.strftime('%Y-%m-%d %H:%M:%S')}"
    )
    lines.append("")
    for source in CATEGORIES:
        items = combined.get(source, [])
        lines.append(f"{source}（{len(items)}）")
        if not items:
            lines.append("无数据或请求失败")
        else:
            for idx, item in enumerate(items, 1):
                t = item.get("title", "")
                d = item.get("desc", "")
                lines.append(f"  {idx}. {t}")
                if d:
                    lines.append(f"     {d}")
        lines.append("")
    return "\n".join(lines)


def send_email_text(subject: str, body: str):
    host = os.environ.get("SMTP_HOST")
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ.get("SMTP_USERNAME")
    password = os.environ.get("SMTP_PASSWORD")
    mail_to = os.environ.get("MAIL_TO")
    mail_from = os.environ.get("MAIL_FROM", user)
    from_name = os.environ.get("MAIL_FROM_NAME", "DailyHot")
    secure = (os.environ.get("SMTP_SECURE") or "starttls").lower()

    if not all([host, user, password, mail_to, mail_from]):
        raise RuntimeError(
            "缺少邮件配置环境变量：SMTP_HOST/SMTP_USERNAME/SMTP_PASSWORD/MAIL_TO/MAIL_FROM"
        )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"{from_name} <{mail_from}>" if from_name else mail_from
    msg["To"] = mail_to
    msg.set_content(body, subtype="plain", charset="utf-8")

    if secure == "ssl":
        with smtplib.SMTP_SSL(host, port) as s:
            s.login(user, password)
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port) as s:
            s.ehlo()
            s.starttls()
            s.login(user, password)
            s.send_message(msg)


def main():
    started = datetime.now()
    combined = {}
    for source in CATEGORIES:
        items = fetch_category(source)
        combined[source] = items
        time.sleep(random.uniform(1.0, 4.0))
    finished = datetime.now()
    body = build_text(combined, started, finished)
    subject_prefix = os.environ.get("MAIL_SUBJECT_PREFIX", "每日热点")
    subject = f"{subject_prefix} {started.strftime('%Y-%m-%d')}"
    send_email_text(subject, body)
    print("已发送邮件。汇总：", {k: len(v) for k, v in combined.items()})


if __name__ == "__main__":
    main()