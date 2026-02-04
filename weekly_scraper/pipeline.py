import os
import csv
from datetime import datetime

from weekly_scraper.scraper import scrape_headings
from weekly_scraper.tagger import classify_headings
from weekly_scraper.mailer import send_csv_email
from weekly_scraper.config import load_config

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


def run_pipeline(config=None, send_email=True):
    """スクレイピング → タグ付け → CSV保存 → メール送信 の一連の処理を実行する"""
    if config is None:
        config = load_config()

    if not config.get("target_url"):
        raise ValueError("対象URLが設定されていません")

    # 1. 見出しを収集
    headings = scrape_headings(
        config["target_url"],
        heading_tags=config.get("heading_tags", ["h1", "h2", "h3", "h4", "h5", "h6"]),
    )

    if not headings:
        raise ValueError("見出しが見つかりませんでした")

    # 2. タグ付け・分類
    custom_categories = config.get("custom_categories", {})
    classified = classify_headings(headings, custom_categories)

    # 3. カテゴリ順にソート
    classified.sort(key=lambda x: x["primary_category"])

    # 4. CSV保存
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f"headings_{timestamp}.csv"
    csv_path = os.path.join(OUTPUT_DIR, csv_filename)

    fieldnames = ["primary_category", "tags", "tag", "text", "source_url", "scraped_at"]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in classified:
            writer.writerow({k: row[k] for k in fieldnames})

    # 5. メール送信
    if send_email and config.get("email_to") and config.get("smtp_user"):
        send_csv_email(config, csv_path)

    return {
        "csv_path": csv_path,
        "heading_count": len(classified),
        "categories": list(set(h["primary_category"] for h in classified)),
        "email_sent": send_email and bool(config.get("email_to")),
    }
