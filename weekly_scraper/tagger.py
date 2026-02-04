import re

# カテゴリとそれに対応するキーワード辞書
DEFAULT_CATEGORIES = {
    "テクノロジー": [
        "AI", "人工知能", "機械学習", "ディープラーニング", "プログラミング",
        "ソフトウェア", "ハードウェア", "クラウド", "IoT", "ブロックチェーン",
        "サイバー", "セキュリティ", "データ", "アプリ", "API", "IT",
        "DX", "デジタル", "ロボット", "自動化", "5G", "6G",
        "半導体", "GPU", "CPU", "スマート", "テック", "tech",
        "Python", "JavaScript", "開発", "エンジニア", "SaaS",
        "technology", "software", "hardware", "computer", "algorithm",
    ],
    "ビジネス・経済": [
        "経済", "株", "市場", "投資", "金融", "企業", "経営",
        "決算", "売上", "利益", "GDP", "インフレ", "為替", "円安", "円高",
        "日経", "ダウ", "NASDAQ", "IPO", "M&A", "スタートアップ",
        "ベンチャー", "起業", "ビジネス", "マーケティング", "広告",
        "業績", "収益", "融資", "銀行", "保険",
        "business", "economy", "market", "stock", "finance",
    ],
    "政治・社会": [
        "政治", "選挙", "国会", "首相", "大統領", "法案", "政策",
        "外交", "安全保障", "防衛", "自衛隊", "条約", "サミット",
        "国連", "EU", "NATO", "内閣", "与党", "野党", "議員",
        "規制", "法律", "裁判", "憲法", "税",
        "politics", "election", "government", "policy", "law",
    ],
    "科学・研究": [
        "研究", "論文", "発見", "実験", "科学", "宇宙", "NASA",
        "JAXA", "量子", "遺伝子", "ゲノム", "物理", "化学",
        "生物", "天文", "気候", "環境", "エネルギー", "再生可能",
        "原子力", "核融合", "素粒子", "ノーベル",
        "science", "research", "discovery", "space", "quantum",
    ],
    "健康・医療": [
        "健康", "医療", "病院", "治療", "ワクチン", "感染",
        "がん", "新薬", "臨床", "WHO", "厚労省", "介護",
        "メンタル", "うつ", "ストレス", "食事", "栄養", "運動",
        "ダイエット", "睡眠", "コロナ", "インフルエンザ",
        "health", "medical", "hospital", "vaccine", "disease",
    ],
    "スポーツ": [
        "野球", "サッカー", "テニス", "バスケ", "ゴルフ",
        "オリンピック", "W杯", "ワールドカップ", "大谷", "MLB",
        "NBA", "FIFA", "Jリーグ", "プロ野球", "甲子園",
        "マラソン", "陸上", "水泳", "柔道", "相撲", "ボクシング",
        "sports", "baseball", "soccer", "football", "tennis",
    ],
    "エンタメ・文化": [
        "映画", "音楽", "ドラマ", "アニメ", "ゲーム", "漫画",
        "芸能", "アイドル", "アーティスト", "ライブ", "コンサート",
        "Netflix", "YouTube", "配信", "エンタメ", "文化",
        "美術", "展覧会", "書籍", "小説", "受賞",
        "entertainment", "movie", "music", "game", "anime",
    ],
    "国際": [
        "アメリカ", "中国", "韓国", "ロシア", "ウクライナ",
        "ヨーロッパ", "アジア", "中東", "アフリカ", "世界",
        "海外", "グローバル", "国際", "貿易", "関税", "輸出", "輸入",
        "international", "global", "world", "trade",
    ],
    "教育": [
        "教育", "学校", "大学", "入試", "受験", "学習",
        "授業", "教師", "生徒", "学生", "文科省", "奨学金",
        "education", "school", "university", "student", "learning",
    ],
}


def generate_tags(text, custom_categories=None):
    """テキストからキーワードマッチングによりタグを生成する"""
    categories = dict(DEFAULT_CATEGORIES)
    if custom_categories:
        for cat, keywords in custom_categories.items():
            if cat in categories:
                categories[cat].extend(keywords)
            else:
                categories[cat] = keywords

    matched_tags = []
    text_lower = text.lower()

    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                if category not in matched_tags:
                    matched_tags.append(category)
                break

    return matched_tags if matched_tags else ["その他"]


def classify_headings(headings, custom_categories=None):
    """見出しリストに対してタグ付けと分類を行う"""
    for heading in headings:
        tags = generate_tags(heading["text"], custom_categories)
        heading["tags"] = ", ".join(tags)
        heading["primary_category"] = tags[0]

    return headings
