from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import os
import glob

from weekly_scraper.config import load_config, save_config
from weekly_scraper.pipeline import run_pipeline

app = Flask(__name__, static_folder="static")
CORS(app)

scheduler = BackgroundScheduler()
scheduler.start()

DAYS_MAP = {
    "monday": "mon", "tuesday": "tue", "wednesday": "wed",
    "thursday": "thu", "friday": "fri", "saturday": "sat", "sunday": "sun",
}


def scheduled_job():
    """スケジューラから呼ばれる定期実行ジョブ"""
    try:
        result = run_pipeline()
        print(f"[Scheduler] 完了: {result['heading_count']}件, CSV: {result['csv_path']}")
    except Exception as e:
        print(f"[Scheduler] エラー: {e}")


def update_scheduler(config):
    """スケジューラのジョブを設定に基づいて更新する"""
    job_id = "weekly_scrape"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    day_of_week = DAYS_MAP.get(config.get("schedule_day", "monday"), "mon")
    hour = config.get("schedule_hour", 9)
    minute = config.get("schedule_minute", 0)

    scheduler.add_job(
        scheduled_job,
        CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute),
        id=job_id,
        replace_existing=True,
    )
    print(f"[Scheduler] 毎週{config.get('schedule_day', 'monday')} {hour}:{minute:02d} に実行予定")


@app.route("/scraper")
def scraper_page():
    return app.send_static_file("scraper.html")


@app.route("/api/scraper/config", methods=["GET"])
def get_config():
    config = load_config()
    safe = {k: v for k, v in config.items() if k != "smtp_password"}
    safe["smtp_password"] = "********" if config.get("smtp_password") else ""
    return jsonify(safe)


@app.route("/api/scraper/config", methods=["POST"])
def update_config():
    data = request.get_json()
    config = load_config()

    for key in data:
        if key == "smtp_password" and data[key] == "********":
            continue
        config[key] = data[key]

    save_config(config)
    update_scheduler(config)
    return jsonify({"status": "ok", "message": "設定を保存しました"})


@app.route("/api/scraper/run", methods=["POST"])
def run_scraper():
    """手動でスクレイピングを実行する"""
    try:
        data = request.get_json() or {}
        send_email = data.get("send_email", False)
        result = run_pipeline(send_email=send_email)
        return jsonify({"status": "ok", **result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route("/api/scraper/history", methods=["GET"])
def get_history():
    """過去のCSVファイル一覧を取得する"""
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    if not os.path.exists(output_dir):
        return jsonify([])

    files = glob.glob(os.path.join(output_dir, "headings_*.csv"))
    files.sort(reverse=True)

    history = []
    for f in files[:20]:
        name = os.path.basename(f)
        size = os.path.getsize(f)
        history.append({"filename": name, "size": size})
    return jsonify(history)


@app.route("/api/scraper/download/<filename>", methods=["GET"])
def download_csv(filename):
    """CSVファイルをダウンロードする"""
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    filepath = os.path.join(output_dir, filename)

    if not os.path.abspath(filepath).startswith(os.path.abspath(output_dir)):
        return jsonify({"error": "不正なパスです"}), 403

    if not os.path.exists(filepath):
        return jsonify({"error": "ファイルが見つかりません"}), 404

    return send_file(filepath, as_attachment=True)


# 起動時にスケジューラを設定
config = load_config()
if config.get("target_url"):
    update_scheduler(config)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
