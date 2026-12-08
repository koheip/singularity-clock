"""シンギュラリティ時計の針を Gemini API（Google検索つき）で見直し、data.json を書き換える。

環境変数:
  GEMINI_API_KEY  … 必須。GitHub の Secrets に保存する。
  GEMINI_MODEL    … 任意。既定は gemini-3.5-flash。
外部ライブラリは使わず、Python 標準ライブラリだけで動く。
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data.json"
MODEL = os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash"
KEY = os.environ.get("GEMINI_API_KEY")

WEIGHTS = {"reason": .20, "agent": .20, "self": .25, "compute": .15, "phys": .10, "society": .10}
NAMES = {
    "reason": "推論・知能（数学・科学・コーディングの難問をどこまで解けるか）",
    "agent": "自律エージェント（長い作業を人の手を借りずにやり遂げる力）",
    "self": "自己改善（AIがAI研究そのものを進め、次のAIを作れるか）",
    "compute": "計算資源（データセンター・電力・半導体の拡大ペース）",
    "phys": "フィジカルAI（ロボットとして現実世界で動き、学べるか）",
    "society": "社会実装（仕事や生活にどれだけ深く組み込まれたか）",
}
MAX_STEP = 5
MAX_HISTORY = 120


def remain_sec(values):
    p = sum(WEIGHTS[k] * values[k] / 100 for k in WEIGHTS)
    return max(0, round(900 * (1 - p) ** 2))


def build_prompt(d, today):
    cur = "\n".join(f"- {k}: {d['values'][k]} … {NAMES[k]}" for k in WEIGHTS)
    keys = ", ".join(f'"{k}"' for k in WEIGHTS)
    return f"""あなたは「シンギュラリティ時計」の評価担当です。今日は {today}（日本時間）です。
Google検索で、前回の評価日 {d.get('updated', '不明')} 以降のAIの主要ニュースを調べてください。
新モデルの発表、ベンチマーク結果、AIエージェントの実用化、AIによるAI研究の自動化、
データセンター・半導体・電力への投資、ロボット／フィジカルAI、企業や社会での導入状況など。
信頼できる一次情報や大手報道を優先してください。

現在の6つの指標（0〜100）:
{cur}

ルール:
- 各指標を0〜100で採点し直す。1回で動かすのは各指標で最大±{MAX_STEP}まで。
- はっきりした根拠のある出来事がなければ動かさない（変化なしでよい）。下げてもよい。

最後に、次の形のJSONだけを ```json と ``` で囲んで出力してください（説明文は不要）。
{{
  "values": {{{keys} の各キーに整数}},
  "reasons": {{各キーに、その点数の根拠を日本語1文}},
  "summary": "今の状況をまとめた日本語1文（60字前後）",
  "note": "今日の主な変化を日本語で短く。変化がなければ「変化なし」"
}}"""


def call_gemini(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "tools": [{"google_search": {}}],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": KEY},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Gemini API エラー {e.code}: {e.read().decode(errors='replace')[:800]}")
    parts = res.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts)


def extract_json(text):
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def main():
    if not KEY:
        sys.exit("GEMINI_API_KEY が設定されていません")
    d = json.loads(DATA.read_text(encoding="utf-8"))
    today = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")

    out = extract_json(call_gemini(build_prompt(d, today)))

    old, new = d["values"], {}
    for k in WEIGHTS:
        try:
            v = int(round(float(out["values"][k])))
        except (KeyError, TypeError, ValueError):
            v = old[k]
        v = max(old[k] - MAX_STEP, min(old[k] + MAX_STEP, v))  # 1回で±5まで
        new[k] = max(0, min(100, v))

    reasons = d.get("reasons", {})
    for k in WEIGHTS:
        r = (out.get("reasons") or {}).get(k)
        if isinstance(r, str) and r.strip():
            reasons[k] = r.strip()[:200]

    sec = remain_sec(new)
    note = str(out.get("note") or "変化なし").strip()[:120]
    hist = [h for h in d.get("history", []) if h.get("date") != today]
    hist.append({"date": today, "sec": sec, "note": note})

    d.update(
        updated=today,
        values=new,
        reasons=reasons,
        summary=str(out.get("summary") or d.get("summary", "")).strip()[:200],
        history=hist[-MAX_HISTORY:],
    )
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    before = remain_sec(old)
    print(f"{today} 残り {before//60}分{before%60:02d}秒 → {sec//60}分{sec%60:02d}秒 / {note}")
    for k in WEIGHTS:
        if new[k] != old[k]:
            print(f"  {k}: {old[k]} → {new[k]}  {reasons.get(k, '')}")


if __name__ == "__main__":
    main()
