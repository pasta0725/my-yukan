"""Automatic voice check for a finished Short (2026-11-10, for the auto shorts: nobody listens before it goes out).
Transcribes the video's audio with Whisper and compares it, as hiragana, with what the script says should be read.
Finds: misreadings (8日間 read as ようとうかん), leftover pieces of other lines (split_tts mistakes), missing lines.

  python3 tools/check_voice.py <video.mp4 or audio> <spec.json> [--out report.json]
spec.json = the short's spec (lines[].say). Runs on GitHub Actions (.github/workflows/voice-check.yml).
Exit code 0 = no difference except English/number notation (similarity_adjusted >= 0.95), 2 = differences to look at (see the report; every difference must be explained or fixed). Numbers/English written differently
in the transcript can show up as small differences; the report gives the context so a person/agent can judge."""
import json, re, sys, difflib, argparse, subprocess


def normalize_body_count(text):
    # pykakasi can read the kanji 体 as からだ even when it follows a number.
    readings = {"2": "にたい", "２": "にたい", "8": "はったい", "８": "はったい"}
    return re.sub(r"(?<![\d.．])([2２8８])\s*体", lambda m: readings[m[1]], text)


MONTHS = ("いち", "に", "さん", "し", "ご", "ろく", "しち", "はち", "く", "じゅう", "じゅういち", "じゅうに")
IRREGULAR_DAYS = {1: "ついたち", 2: "ふつか", 3: "みっか", 4: "よっか", 5: "いつか", 6: "むいか",
                  7: "なのか", 8: "ようか", 9: "ここのか", 10: "とおか", 14: "じゅうよっか",
                  20: "はつか", 24: "にじゅうよっか"}


def normalize_calendar_date(text):
    def reading(match):
        month, day = map(int, match.groups())
        if 1 <= month <= 12 and day in IRREGULAR_DAYS:
            return f"{MONTHS[month - 1]}がつ{IRREGULAR_DAYS[day]}"
        return match[0]

    # A bare 3日 can be a duration. Only change readings in a month-and-day date.
    return re.sub(r"(?<![\d.．])([0-9０-９]{1,2})[ \t]*月[ \t]*([0-9０-９]{1,2})[ \t]*日(?![間目])", reading, text)


def normalize_bun(text):
    # Issue #134 (2026-12-27): 「4万8000円分」 is えんぶん, but pykakasi reads 分 as ふん (minutes). Only counters whose reading
    # never changes; 人分 is left alone (ひとりぶん・ふたりぶん・さんにんぶん depend on the number).
    return re.sub(r"(円|えん|個|回)分", lambda m: {"円": "えん", "えん": "えん", "個": "こ", "回": "かい"}[m[1]] + "ぶん", text)


def normalize_kana_numbers(text):
    # Issue #108 (2026-12-31): the script writes numbers in hiragana (約さんじゅうびょう後), so pykakasi does not see a number and
    # reads 約 as つま and 後 as のち. Only 約 before a number, and 後 right after a time unit written in hiragana.
    number = r"[0-9０-９]|いち|いっ|に|さん|よん|ご|ろく|ろっ|なな|しち|はち|はっ|きゅう|じゅう|じゅっ|ひゃく|せん|れい"
    text = re.sub(rf"(?<![一-龯々])約(?=[ \t]*(?:{number}))", "やく", text)
    return re.sub(r"(びょう|ふん|ぷん|じかん)後(?![一-龯々ろ])", r"\1ご", text)


def only_notation(expected, heard):
    """The transcript wrote the word with letters/digits: はっこ -> 8こ, ろっぽん -> 6ほん. Issues #113/#122 (2026-12-25): digits with
    a counter of one or two kana count too. A longer kana tail may be a different word, so it still needs a look."""
    return bool(re.fullmatch(r"[ぁ-ゖ]+", expected) and re.fullmatch(r"[0-9a-z.,%+]+|[0-9.,]*[0-9][ぁ-ゖ]{1,2}", heard))


if sys.argv[1:] == ["--selftest"]:
    assert all(only_notation(*x) for x in (("はっこ", "8"), ("ぐぐる", "google"), ("ろっぽ", "6ほ"), ("ひとり", "1にん")))
    assert not any(only_notation(*x) for x in (("あと", "のち"), ("たてば", "へてば"), ("ろっぽん", "6ほんです"), ("せん", "選"), ("6", "9ほ")))
    with open("shorts/rina_dqm4/spec.json", encoding="utf-8") as f:
        script = {line["scene"]: line["say"] for line in json.load(f)["lines"]}
    for scene, reading, written in (("haigo", "にたい", "2体"), ("taiken", "はったい", "8体")):
        said = script[scene]
        assert reading in said
        assert normalize_body_count(said.replace(reading, written)) == said
    assert normalize_body_count("２体・８体") == "にたい・はったい"
    assert normalize_body_count("18体、1.2体、2からだ、体験版") == "18体、1.2体、2からだ、体験版"
    assert normalize_body_count("8体") != normalize_body_count("2体")
    with open("shorts/rina_btc_crash/spec.json", encoding="utf-8") as f:
        date_line = next(line for line in json.load(f)["lines"] if line["scene"] == "when")
    spoken_date = date_line["say"].split("、", 1)[0]
    written_date = date_line["show"].split("、", 1)[0]
    assert normalize_calendar_date(written_date) == spoken_date
    assert normalize_calendar_date("１２月 ４日、4月20日、9月24日") == "じゅうにがつよっか、しがつはつか、くがつにじゅうよっか"
    assert normalize_calendar_date("12月4日") != spoken_date
    assert normalize_calendar_date("3日、8日間、12月3日目、12月3日間、12月13日、13月3日、2.12月3日") == (
        "3日、8日間、12月3日目、12月3日間、12月13日、13月3日、2.12月3日"
    )
    assert normalize_bun("4万8000円分の、よんまんはっせんえん分、1回分、3個分") == "4万8000えんぶんの、よんまんはっせんえんぶん、1かいぶん、3こぶん"
    assert normalize_bun("10分、1人分、自分") == "10分、1人分、自分"
    with open("shorts/rina_apollo8/spec.json", encoding="utf-8") as f:
        script = {line["scene"]: normalize_kana_numbers(line["say"]) for line in json.load(f)["lines"]}
    assert "やくさんじゅうびょうごの" in script["tease"] and "じゅうななふんごに" in script["record"]
    assert "やくきゅうびょうご。" in script["check"] and "前後きゅうじゅうびょう" in script["check"]
    same = "予約した後、契約に、約束、止めた後、午後、ふん後ろ、びょう後半"
    assert normalize_kana_numbers(same) == same
    sys.exit(0)

ap = argparse.ArgumentParser(); ap.add_argument("media"); ap.add_argument("spec"); ap.add_argument("--out", default="voice_report.json")
ap.add_argument("--model", default="large-v3-turbo")
a = ap.parse_args()

import pykakasi
kks = pykakasi.kakasi()
def kana(t):
    t = re.sub(r"\{SEC\}", "", t)
    t = normalize_kana_numbers(normalize_bun(normalize_calendar_date(normalize_body_count(t))))
    h = "".join(x["hira"] for x in kks.convert(t))
    return re.sub(r"[\s、。,.!?！？「」『』（）()・…ー〜~\-:：]", "", h).lower()

wav = "/tmp/voice_check.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.media, "-ac", "1", "-ar", "16000", wav], check=True)
from faster_whisper import WhisperModel
m = WhisperModel(a.model, device="cpu", compute_type="int8")
import wave, numpy as np   # pass samples, not the path (PyAV 15 broke faster-whisper's own file reading)
with wave.open(wav) as w: audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
segs, _ = m.transcribe(audio, language="ja", beam_size=5, vad_filter=False, condition_on_previous_text=False)
segs = list(segs)
heard_txt = "".join(s.text for s in segs)

spec = json.load(open(a.spec, encoding="utf-8"))
lines = [l for l in spec["lines"] if l.get("say")]
want = [(i, kana(l["say"])) for i, l in enumerate(lines)]
W = "".join(k for _, k in want); H = kana(heard_txt)
owner = []  # which script line each char of W belongs to
for i, k in want: owner += [i] * len(k)

sm = difflib.SequenceMatcher(None, W, H, autojunk=False)
issues = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal": continue
    li = owner[min(i1, len(owner) - 1)] if owner else -1
    issues.append({"kind": {"replace": "読みが違う", "delete": "読まれていない", "insert": "台本にない声"}[op],
                   "line": li + 1, "say": lines[li]["say"] if li >= 0 else "",
                   "expected": W[i1:i2], "heard": H[j1:j2], "context_heard": H[max(0, j1 - 8):j2 + 8]})
# the intro line's {SEC} is spoken as e.g. 「1分」「40秒」 - not an error
issues = [x for x in issues if not ("{SEC}" in x["say"] and x["kind"] == "台本にない声" and re.fullmatch(r"[0-9０-９いちにさんよんごろくななはちきゅうじゅっぷふんびょう]+", x["heard"]))]
# every difference is listed: one character is enough for a misreading (8日間 read as ようとうかん was heard as 用途間 = よう「と」かん).
# Usually only 3-6 differences, mostly numbers/English written differently - judge each one.
# Issue #10 (2026-11-12): the transcript writes English names and numbers as letters/digits (グーグル -> google, はっこ -> 8こ).
# Those are marked 表記の違い and counted as matching in similarity_adjusted; anything else still needs a look.
for x in issues:
    if x["kind"] == "読みが違う" and only_notation(x["expected"], x["heard"]):
        x["kind"] = "表記の違い（英字・数字）"
note = [x for x in issues if x["kind"].startswith("表記")]
big = [x for x in issues if not x["kind"].startswith("表記")]
fixed = sum(len(x["expected"]) for x in note) * 2
adj = min(1.0, (sum(t.size for t in sm.get_matching_blocks()) * 2 + fixed) / max(1, len(W) + len(H) - sum(len(x["heard"]) - len(x["expected"]) for x in note)))
rep = {"similarity": round(sm.ratio(), 3), "similarity_adjusted": round(adj, 3), "issues": big, "notation": note, "issues_all": len(issues), "heard": heard_txt,
       "segments": [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text} for s in segs]}
json.dump(rep, open(a.out, "w"), ensure_ascii=False, indent=1)
print("similarity", rep["similarity"], "adjusted", rep["similarity_adjusted"], "| differences:", len(big), "| notation only:", len(note))
for x in big + note: print(f'  line {x["line"]} {x["kind"]}: expected「{x["expected"]}」 heard「{x["heard"]}」  …{x["context_heard"]}…')
sys.exit(0 if rep["similarity_adjusted"] >= 0.95 and not big else 2)
