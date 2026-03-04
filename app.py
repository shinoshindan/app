"""
第二次大戦後の国際関係図 & クイズアプリ
Post-WWII International Relations Diagram & Quiz App
"""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import random

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)

# ===== データ定義 =====

COUNTRIES = {
    "us": {"name": "アメリカ", "name_en": "USA", "color": "#3B82F6", "flag": "🇺🇸"},
    "jp": {"name": "日本", "name_en": "Japan", "color": "#EF4444", "flag": "🇯🇵"},
    "cn": {"name": "中国", "name_en": "China", "color": "#F59E0B", "flag": "🇨🇳"},
    "eu": {"name": "EU/西欧", "name_en": "EU/W.Europe", "color": "#10B981", "flag": "🇪🇺"},
    "ru": {"name": "ソ連/ロシア", "name_en": "USSR/Russia", "color": "#8B5CF6", "flag": "🇷🇺"},
}

# 関係性レベル: -3(戦争/敵対) ~ +3(同盟/緊密)
ERAS = [
    {
        "id": "cold_war_early",
        "name": "冷戦初期",
        "name_en": "Early Cold War",
        "period": "1947–1962",
        "description": "鉄のカーテンが降り、世界は東西二つの陣営に分断された。朝鮮戦争、キューバ危機など緊張が頂点に達した時代。",
        "key_events": [
            "1947年: トルーマン・ドクトリン、マーシャル・プラン",
            "1949年: NATO設立、中華人民共和国成立",
            "1950–53年: 朝鮮戦争",
            "1951年: サンフランシスコ講和条約・日米安保条約",
            "1957年: ソ連がスプートニク打ち上げ",
            "1962年: キューバ危機",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": -3, "type": "rivalry", "label": "冷戦・核対立"},
            {"from": "us", "to": "jp", "level": 2, "type": "alliance", "label": "日米安保・占領から同盟へ"},
            {"from": "us", "to": "eu", "level": 3, "type": "alliance", "label": "NATO同盟・マーシャルプラン"},
            {"from": "us", "to": "cn", "level": -2, "type": "tension", "label": "朝鮮戦争で対立・国交なし"},
            {"from": "jp", "to": "cn", "level": -2, "type": "tension", "label": "国交なし・戦後未解決"},
            {"from": "jp", "to": "ru", "level": -1, "type": "tension", "label": "北方領土問題・平和条約なし"},
            {"from": "jp", "to": "eu", "level": 1, "type": "cooperation", "label": "経済復興・貿易開始"},
            {"from": "cn", "to": "ru", "level": 3, "type": "alliance", "label": "中ソ友好同盟条約"},
            {"from": "eu", "to": "ru", "level": -2, "type": "rivalry", "label": "東西分断・ベルリンの壁"},
            {"from": "cn", "to": "eu", "level": -1, "type": "tension", "label": "イデオロギー対立"},
        ],
    },
    {
        "id": "detente",
        "name": "デタント(緊張緩和)期",
        "name_en": "Détente Era",
        "period": "1963–1979",
        "description": "米ソ間で核軍縮交渉が進み、ニクソン訪中で国際関係が大きく変化。日本は高度経済成長を遂げ、欧州統合が進展した。",
        "key_events": [
            "1963年: 部分的核実験禁止条約",
            "1965年: 日韓基本条約",
            "1969年: 中ソ国境紛争",
            "1971年: ニクソン・ショック（金本位制離脱＆訪中発表）",
            "1972年: ニクソン訪中、日中国交正常化、SALT I",
            "1975年: ヘルシンキ宣言、ベトナム戦争終結",
            "1978年: 日中平和友好条約、鄧小平の改革開放",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": -1, "type": "rivalry", "label": "デタント・軍縮交渉"},
            {"from": "us", "to": "jp", "level": 2, "type": "alliance", "label": "同盟維持・経済摩擦の芽"},
            {"from": "us", "to": "eu", "level": 3, "type": "alliance", "label": "NATO継続・経済協力"},
            {"from": "us", "to": "cn", "level": 1, "type": "cooperation", "label": "ニクソン訪中・国交正常化へ"},
            {"from": "jp", "to": "cn", "level": 2, "type": "cooperation", "label": "日中国交正常化・経済交流"},
            {"from": "jp", "to": "ru", "level": 0, "type": "neutral", "label": "経済交流・領土問題継続"},
            {"from": "jp", "to": "eu", "level": 2, "type": "trade", "label": "貿易拡大・経済大国化"},
            {"from": "cn", "to": "ru", "level": -2, "type": "tension", "label": "中ソ対立・国境紛争"},
            {"from": "eu", "to": "ru", "level": 0, "type": "neutral", "label": "東方外交・緊張緩和"},
            {"from": "cn", "to": "eu", "level": 0, "type": "neutral", "label": "関係改善の模索"},
        ],
    },
    {
        "id": "new_cold_war",
        "name": "新冷戦期",
        "name_en": "New Cold War",
        "period": "1979–1985",
        "description": "ソ連のアフガニスタン侵攻により緊張が再燃。レーガンの「悪の帝国」演説やSDI構想で軍拡競争が激化した。",
        "key_events": [
            "1979年: ソ連アフガニスタン侵攻、イラン革命",
            "1980年: モスクワ五輪ボイコット",
            "1981年: レーガン大統領就任",
            "1983年: SDI(戦略防衛構想)発表、大韓航空機撃墜事件",
            "1984年: ロサンゼルス五輪ソ連ボイコット",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": -3, "type": "rivalry", "label": "新冷戦・軍拡競争"},
            {"from": "us", "to": "jp", "level": 2, "type": "alliance", "label": "同盟強化・貿易摩擦激化"},
            {"from": "us", "to": "eu", "level": 2, "type": "alliance", "label": "NATO強化・ミサイル配備"},
            {"from": "us", "to": "cn", "level": 1, "type": "cooperation", "label": "対ソ戦略的連携"},
            {"from": "jp", "to": "cn", "level": 1, "type": "trade", "label": "経済交流拡大"},
            {"from": "jp", "to": "ru", "level": -1, "type": "tension", "label": "大韓航空機事件で悪化"},
            {"from": "jp", "to": "eu", "level": 2, "type": "trade", "label": "貿易摩擦も含む経済関係"},
            {"from": "cn", "to": "ru", "level": -1, "type": "tension", "label": "関係改善の兆し"},
            {"from": "eu", "to": "ru", "level": -2, "type": "tension", "label": "ミサイル危機・緊張"},
            {"from": "cn", "to": "eu", "level": 1, "type": "cooperation", "label": "改革開放で接近"},
        ],
    },
    {
        "id": "cold_war_end",
        "name": "冷戦終結期",
        "name_en": "End of Cold War",
        "period": "1985–1991",
        "description": "ゴルバチョフのペレストロイカ、ベルリンの壁崩壊、そしてソ連崩壊。世界秩序が根本から変わった激動の時代。",
        "key_events": [
            "1985年: ゴルバチョフ書記長就任、ペレストロイカ開始",
            "1987年: INF全廃条約",
            "1989年: 天安門事件、ベルリンの壁崩壊、東欧革命",
            "1990年: ドイツ統一",
            "1991年: 湾岸戦争、ソ連崩壊",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": 1, "type": "cooperation", "label": "軍縮合意・冷戦終結"},
            {"from": "us", "to": "jp", "level": 2, "type": "alliance", "label": "同盟維持・バブル期摩擦"},
            {"from": "us", "to": "eu", "level": 3, "type": "alliance", "label": "冷戦勝利・NATO拡大議論"},
            {"from": "us", "to": "cn", "level": -1, "type": "tension", "label": "天安門事件後の制裁"},
            {"from": "jp", "to": "cn", "level": 0, "type": "neutral", "label": "天安門後の慎重な関係"},
            {"from": "jp", "to": "ru", "level": 0, "type": "neutral", "label": "ゴルバチョフ訪日"},
            {"from": "jp", "to": "eu", "level": 2, "type": "trade", "label": "バブル経済・投資拡大"},
            {"from": "cn", "to": "ru", "level": 1, "type": "cooperation", "label": "関係正常化"},
            {"from": "eu", "to": "ru", "level": 2, "type": "cooperation", "label": "ドイツ統一・関係改善"},
            {"from": "cn", "to": "eu", "level": -1, "type": "tension", "label": "天安門事件後の制裁"},
        ],
    },
    {
        "id": "post_cold_war",
        "name": "ポスト冷戦期",
        "name_en": "Post-Cold War",
        "period": "1991–2001",
        "description": "アメリカ一極体制の時代。グローバリゼーションが加速し、EU統合が深化。中国のWTO加盟に向けた動きが本格化した。",
        "key_events": [
            "1993年: EU発足（マーストリヒト条約）",
            "1995年: WTO設立",
            "1997年: アジア通貨危機、香港返還",
            "1999年: NATO東方拡大（ポーランド等加盟）、コソボ紛争",
            "2000年: プーチン大統領就任",
            "2001年: 中国WTO加盟、9.11同時多発テロ",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": 0, "type": "neutral", "label": "パートナーシップ模索・NATO拡大で摩擦"},
            {"from": "us", "to": "jp", "level": 3, "type": "alliance", "label": "日米同盟再定義"},
            {"from": "us", "to": "eu", "level": 3, "type": "alliance", "label": "自由主義秩序の推進"},
            {"from": "us", "to": "cn", "level": 1, "type": "trade", "label": "関与政策・経済交流拡大"},
            {"from": "jp", "to": "cn", "level": 1, "type": "trade", "label": "経済関係深化・歴史問題"},
            {"from": "jp", "to": "ru", "level": 0, "type": "neutral", "label": "領土交渉・経済協力"},
            {"from": "jp", "to": "eu", "level": 2, "type": "cooperation", "label": "失われた10年・関係維持"},
            {"from": "cn", "to": "ru", "level": 1, "type": "cooperation", "label": "戦略的パートナーシップ"},
            {"from": "eu", "to": "ru", "level": 1, "type": "cooperation", "label": "エネルギー協力・EU拡大"},
            {"from": "cn", "to": "eu", "level": 1, "type": "trade", "label": "貿易拡大・WTO加盟"},
        ],
    },
    {
        "id": "war_on_terror",
        "name": "対テロ戦争期",
        "name_en": "War on Terror Era",
        "period": "2001–2008",
        "description": "9.11後の対テロ戦争でアメリカが中東に注力。イラク戦争で欧米に亀裂。中国が急速に台頭し、BRICsが注目された。",
        "key_events": [
            "2001年: アフガニスタン戦争開始",
            "2003年: イラク戦争（仏独が反対）",
            "2004年: EU東方拡大（10カ国加盟）",
            "2005年: 中国の反日デモ",
            "2007年: ミュンヘン安全保障会議でプーチン演説",
            "2008年: リーマン・ショック、ロシア・グルジア戦争、北京五輪",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": 0, "type": "neutral", "label": "対テロ協力→関係悪化"},
            {"from": "us", "to": "jp", "level": 3, "type": "alliance", "label": "対テロ協力・同盟強化"},
            {"from": "us", "to": "eu", "level": 1, "type": "alliance", "label": "イラク戦争で亀裂"},
            {"from": "us", "to": "cn", "level": 0, "type": "trade", "label": "経済相互依存・人権問題"},
            {"from": "jp", "to": "cn", "level": -1, "type": "tension", "label": "靖国問題・反日デモ"},
            {"from": "jp", "to": "ru", "level": 0, "type": "neutral", "label": "経済協力模索"},
            {"from": "jp", "to": "eu", "level": 2, "type": "cooperation", "label": "価値観外交"},
            {"from": "cn", "to": "ru", "level": 2, "type": "cooperation", "label": "上海協力機構・連携強化"},
            {"from": "eu", "to": "ru", "level": 0, "type": "neutral", "label": "エネルギー依存・懸念"},
            {"from": "cn", "to": "eu", "level": 1, "type": "trade", "label": "貿易急拡大"},
        ],
    },
    {
        "id": "multipolar",
        "name": "多極化の時代",
        "name_en": "Multipolar World",
        "period": "2008–2020",
        "description": "リーマン・ショック後の世界秩序の変容。中国の台頭、ロシアのクリミア併合、ブレグジット、米中対立の激化など、既存秩序が揺らいだ。",
        "key_events": [
            "2010年: 中国がGDP世界第2位に",
            "2012年: 習近平体制発足、尖閣諸島国有化",
            "2014年: ロシアのクリミア併合、対露制裁",
            "2016年: ブレグジット国民投票、トランプ大統領当選",
            "2018年: 米中貿易戦争開始",
            "2020年: COVID-19パンデミック",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": -2, "type": "rivalry", "label": "クリミア制裁・選挙干渉疑惑"},
            {"from": "us", "to": "jp", "level": 3, "type": "alliance", "label": "インド太平洋戦略・同盟深化"},
            {"from": "us", "to": "eu", "level": 1, "type": "alliance", "label": "トランプ政権で亀裂"},
            {"from": "us", "to": "cn", "level": -2, "type": "rivalry", "label": "貿易戦争・技術覇権争い"},
            {"from": "jp", "to": "cn", "level": -1, "type": "tension", "label": "尖閣問題・経済依存"},
            {"from": "jp", "to": "ru", "level": 0, "type": "neutral", "label": "領土交渉・経済協力"},
            {"from": "jp", "to": "eu", "level": 2, "type": "cooperation", "label": "日EU・EPA締結"},
            {"from": "cn", "to": "ru", "level": 2, "type": "cooperation", "label": "戦略的パートナーシップ強化"},
            {"from": "eu", "to": "ru", "level": -2, "type": "tension", "label": "クリミア制裁・エネルギー問題"},
            {"from": "cn", "to": "eu", "level": 0, "type": "neutral", "label": "一帯一路・警戒感"},
        ],
    },
    {
        "id": "new_confrontation",
        "name": "新対立の時代",
        "name_en": "New Confrontation Era",
        "period": "2020–現在",
        "description": "コロナ後の世界でブロック化が加速。ロシアのウクライナ侵攻で冷戦後の秩序が崩壊し、米中対立が構造化。新たな陣営対立の時代へ。",
        "key_events": [
            "2020年: COVID-19パンデミック、米中対立激化",
            "2021年: バイデン政権発足、AUKUS設立",
            "2022年: ロシアのウクライナ侵攻、大規模対露制裁",
            "2023年: 中国の台湾圧力強化、G7広島サミット",
            "2024年: NATO東京連絡事務所議論",
        ],
        "relations": [
            {"from": "us", "to": "ru", "level": -3, "type": "conflict", "label": "ウクライナ侵攻で対立激化"},
            {"from": "us", "to": "jp", "level": 3, "type": "alliance", "label": "同盟史上最強レベル"},
            {"from": "us", "to": "eu", "level": 2, "type": "alliance", "label": "対露結束・NATO再強化"},
            {"from": "us", "to": "cn", "level": -3, "type": "rivalry", "label": "体制間競争・台湾問題"},
            {"from": "jp", "to": "cn", "level": -2, "type": "tension", "label": "台湾有事懸念・経済デカップリング"},
            {"from": "jp", "to": "ru", "level": -2, "type": "tension", "label": "ウクライナ問題で対立"},
            {"from": "jp", "to": "eu", "level": 3, "type": "alliance", "label": "価値観同盟・安保協力"},
            {"from": "cn", "to": "ru", "level": 3, "type": "alliance", "label": "「無制限のパートナーシップ」"},
            {"from": "eu", "to": "ru", "level": -3, "type": "conflict", "label": "ウクライナ侵攻で断絶"},
            {"from": "cn", "to": "eu", "level": -1, "type": "tension", "label": "デリスキング・警戒強化"},
        ],
    },
]


def generate_quiz_questions():
    """クイズ問題を動的に生成する"""
    questions = []

    # タイプ1: 特定の時代の関係を問う
    for era in ERAS:
        for rel in era["relations"]:
            from_c = COUNTRIES[rel["from"]]
            to_c = COUNTRIES[rel["to"]]
            q = {
                "type": "relation",
                "era_id": era["id"],
                "question": f"「{era['name']}」({era['period']})における{from_c['name']}と{to_c['name']}の関係は？",
                "correct": rel["label"],
                "correct_level": rel["level"],
                "options": [],
            }
            other_labels = []
            for other_era in ERAS:
                if other_era["id"] == era["id"]:
                    continue
                for other_rel in other_era["relations"]:
                    if (
                        other_rel["from"] == rel["from"]
                        and other_rel["to"] == rel["to"]
                        and other_rel["label"] != rel["label"]
                    ):
                        other_labels.append(other_rel["label"])
            if len(other_labels) >= 2:
                distractors = random.sample(other_labels, min(3, len(other_labels)))
                q["options"] = [rel["label"]] + distractors
                random.shuffle(q["options"])
                questions.append(q)

    # タイプ2: 出来事がどの時代かを問う
    for era in ERAS:
        for event in era["key_events"]:
            other_eras = [e for e in ERAS if e["id"] != era["id"]]
            if len(other_eras) >= 3:
                distractors = random.sample(other_eras, 3)
                q = {
                    "type": "event_era",
                    "era_id": era["id"],
                    "question": f"次の出来事はどの時代？\n「{event}」",
                    "correct": era["name"],
                    "options": [era["name"]] + [d["name"] for d in distractors],
                }
                random.shuffle(q["options"])
                questions.append(q)

    # タイプ3: 関係の変化を問う
    country_pairs = set()
    for era in ERAS:
        for rel in era["relations"]:
            country_pairs.add((rel["from"], rel["to"]))

    for pair in country_pairs:
        pair_history = []
        for era in ERAS:
            for rel in era["relations"]:
                if rel["from"] == pair[0] and rel["to"] == pair[1]:
                    pair_history.append({"era": era, "rel": rel})
        for i in range(1, len(pair_history)):
            prev = pair_history[i - 1]
            curr = pair_history[i]
            diff = abs(curr["rel"]["level"] - prev["rel"]["level"])
            if diff >= 2:
                from_c = COUNTRIES[pair[0]]
                to_c = COUNTRIES[pair[1]]
                direction = (
                    "改善" if curr["rel"]["level"] > prev["rel"]["level"] else "悪化"
                )
                q = {
                    "type": "change",
                    "era_id": curr["era"]["id"],
                    "question": f"{from_c['name']}と{to_c['name']}の関係が「{prev['era']['name']}」から「{curr['era']['name']}」にかけて大きく{direction}しましたが、その主な要因は？",
                    "correct": curr["rel"]["label"],
                    "options": [],
                }
                other_labels = [
                    r["label"]
                    for e in ERAS
                    for r in e["relations"]
                    if r["label"] != curr["rel"]["label"]
                    and (r["from"] == pair[0] or r["to"] == pair[1])
                ]
                unique_labels = list(set(other_labels))
                if len(unique_labels) >= 3:
                    distractors = random.sample(unique_labels, 3)
                    q["options"] = [curr["rel"]["label"]] + distractors
                    random.shuffle(q["options"])
                    questions.append(q)

    return questions


# ===== API エンドポイント =====


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/countries")
def get_countries():
    return jsonify(COUNTRIES)


@app.route("/api/eras")
def get_eras():
    return jsonify(ERAS)


@app.route("/api/era/<era_id>")
def get_era(era_id):
    era = next((e for e in ERAS if e["id"] == era_id), None)
    if era is None:
        return jsonify({"error": "Era not found"}), 404
    return jsonify(era)


@app.route("/api/quiz")
def get_quiz():
    all_questions = generate_quiz_questions()
    selected = random.sample(all_questions, min(10, len(all_questions)))
    return jsonify(selected)


@app.route("/api/timeline/<country_from>/<country_to>")
def get_timeline(country_from, country_to):
    """2国間の関係の時系列変化を取得"""
    if country_from not in COUNTRIES or country_to not in COUNTRIES:
        return jsonify({"error": "Country not found"}), 404
    timeline = []
    for era in ERAS:
        for rel in era["relations"]:
            if rel["from"] == country_from and rel["to"] == country_to:
                timeline.append(
                    {
                        "era_id": era["id"],
                        "era_name": era["name"],
                        "period": era["period"],
                        "level": rel["level"],
                        "type": rel["type"],
                        "label": rel["label"],
                    }
                )
    return jsonify(
        {
            "from": COUNTRIES[country_from],
            "to": COUNTRIES[country_to],
            "timeline": timeline,
        }
    )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
