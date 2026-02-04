import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import os


def send_csv_email(config, csv_path):
    """分類済みCSVファイルをメールで送信する"""
    msg = MIMEMultipart()
    msg["From"] = config["email_from"]
    msg["To"] = config["email_to"]
    msg["Subject"] = f"【週次レポート】見出し収集・分類結果 ({datetime.now().strftime('%Y-%m-%d')})"

    body = (
        f"お疲れ様です。\n\n"
        f"週次の見出し収集・分類レポートをお送りします。\n\n"
        f"対象URL: {config['target_url']}\n"
        f"収集日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"添付のCSVファイルをご確認ください。\n\n"
        f"---\n"
        f"Weekly Headline Scraper (自動送信)"
    )
    msg.attach(MIMEText(body, "plain", "utf-8"))

    filename = os.path.basename(csv_path)
    with open(csv_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f"attachment; filename={filename}")
    msg.attach(part)

    with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
        server.starttls()
        server.login(config["smtp_user"], config["smtp_password"])
        server.sendmail(config["email_from"], config["email_to"], msg.as_string())
