"""Split narration made in groups (several lines in one TTS request, joined by newlines) back into one WAV per line.
Saves the daily TTS quota: 16 lines -> 4 requests.
usage: python3 tools/split_tts.py <lines.json of the groups> <dir with s1.wav..sN.wav of the groups> <out_dir>
writes out_dir/s1.wav ... one per line (numbered across all groups) and prints each length.
Cut points: use pauses of at least 0.8 seconds if there is exactly one per line break. Otherwise use the
character counts and prefer longer pauses. Run with --selftest to check pause selection.
Prints CHECK when a line is much slower/faster than the others or was cut at a very short pause (a cut in the wrong place;
listen to it / compare with the voice check). Exit code 3 if any CHECK (2026-11-12: groups grew to 6-8 lines).
Issue #99: Gemini often reads its directions aloud first. If faster-whisper is installed, the start of the first line is looked
for in the first 75 seconds and everything before it is dropped (prints HEAD); if it is not found, nothing is dropped.
If the whole group is then read a second time, the second reading is dropped too (prints REPEAT)."""
import difflib, json, os, re, sys, wave


def nearest_gaps(gaps, weights, first, last):
    total = sum(weights)
    used = set()
    for k in range(1, len(weights)):
        want = first + (last - first) * sum(weights[:k]) / total
        # 長い間を優先しすぎると、文の途中の読点で切ってしまう。
        best = min((g for g in gaps if g not in used),
                   key=lambda g: abs((g[0] + g[1]) / 2 - want) - (g[1] - g[0]))
        used.add(best)
    return sorted(used)


def select_gaps(gaps, weights, first, last):
    cut_count = len(weights) - 1
    # 長い無音の数が文の切れ目の数と合えば、読む速さが文ごとに違ってもその位置を使う。
    clear_gaps = [gap for gap in gaps if gap[1] - gap[0] >= 80]
    if len(clear_gaps) == cut_count:
        return sorted(clear_gaps)

    # 0.5秒以上の間を先に試し、文ごとの長さが自然なときに採用する。
    long_gaps = [gap for gap in gaps if gap[1] - gap[0] >= 50]
    if cut_count and len(long_gaps) >= cut_count:
        cuts = nearest_gaps(long_gaps, weights, first, last)
        bounds = [first] + [(start + end) // 2 for start, end in cuts] + [last]
        rate = (last - first) / sum(weights)
        if all(weight < 6 or 0.6 < (end - start) / weight / rate < 1.7
               for start, end, weight in zip(bounds, bounds[1:], weights)):
            return cuts
    return nearest_gaps(gaps, weights, first, last)


norm = lambda s: re.sub(r"[\s、。，．,.!?！？「」『』（）()・…ー〜~]", "", s)
like = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def near_gap(gaps, second):
    """The pause just before a word heard at this second. Whisper often puts the start of a word inside the pause before it."""
    t = second * 100
    return min((g for g in gaps if min(g[0] - 20, g[1] - 80) <= t <= g[1] + 80), key=lambda g: abs(g[1] - t), default=None)


def find_head(words, gaps, line):
    """words: [(start second, text)] heard, gaps: pauses in 0.01 s. The pause just before the first script line, or None
    when the audio already starts with it, the line was not heard clearly, or there is no pause next to it."""
    want = norm(line)
    if len(want) < 6 or not words: return None
    heard = [norm(text) for _, text in words]
    sims = [like(want, "".join(heard[i:])[:len(want)]) for i in range(len(words))]
    best = max(sims)
    if best < 0.6: return None
    k = 0   # the script is the first thing heard; the English before it can be missing from the transcript (12/30)
    if sims[0] < best - 0.2:   # the first good place: the lines are sometimes read twice
        i = next(i for i, s in enumerate(sims) if s >= max(0.6, best - 0.1))
        k = max(range(i, min(i + 6, len(sims))), key=lambda j: sims[j])
    return near_gap(gaps, words[k][0]) if words[k][0] >= 3 else None


def head_note(words, gaps, line):
    """For the log when nothing was dropped: where the first script line was heard best, and whether a pause is next to it."""
    want, heard = norm(line), [norm(text) for _, text in words]
    sim, i = max((like(want, "".join(heard[i:])[:len(want)]), -i) for i in range(len(words)))
    t = words[-i][0]
    return f"line 1 heard best at {t:.1f}s, similarity {sim:.2f}, {'a' if near_gap(gaps, t) else 'NO'} pause next to it"


def find_repeat(words, gaps, lines, start):
    """The pause before a second reading of the whole group, or None. start: where the script begins (0.01 s).
    Both the part before the pause and the part after it must match all the lines."""
    want, first = norm("".join(lines)), norm(lines[0]); part = [(t, norm(text)) for t, text in words if t * 100 >= start - 80]
    best, found = 0, None
    for j in range(1, len(part)):
        a, b = "".join(w for _, w in part[:j]), "".join(w for _, w in part[j:])[:len(want)]
        if len(want) < 6 or min(len(a), len(b)) < 0.8 * len(want): continue
        r1, r2 = like(want, a), min(like(want, b), like(first, b[:len(first)]))
        if min(r1, r2) >= 0.6 and r1 + r2 > best: best, found = r1 + r2, near_gap(gaps, part[j][0])
    return found


def hear_words(x, sr):
    """The first 75 seconds as [(start second, text)]; [] without faster-whisper (then nothing is dropped)."""
    try:
        from faster_whisper import WhisperModel
        y = x[:75 * sr].astype(np.float32) / 32768
        y = np.interp(np.arange(0, len(y), sr / 16000), np.arange(len(y)), y).astype(np.float32)
        m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
        return [(w.start, w.word) for s in m.transcribe(y, language="ja", beam_size=5, word_timestamps=True)[0] for w in s.words or []]
    except Exception as e:
        print(f"(start of the script not checked: {type(e).__name__})")
        return []


if sys.argv[1:] == ["--selftest"]:
    short_pause, first_end, second_end = (190, 210), (260, 310), (420, 480)
    assert select_gaps([short_pause, first_end, second_end], [10, 10, 10], 0, 600) == [first_end, second_end]
    assert select_gaps([short_pause, second_end], [10, 10, 10], 0, 600) == [short_pause, second_end]
    assert select_gaps([(40, 100), short_pause, second_end], [10, 10, 10], 0, 600) == [short_pause, second_end]
    comma, first_end, second_end, extra_pause = (285, 315), (400, 480), (610, 690), (720, 780)
    assert select_gaps([comma, first_end, second_end, extra_pause], [10, 10, 10], 0, 900) == [first_end, second_end]
    comma, first_end, second_end = (474, 547), (575, 635), (1110, 1170)
    assert select_gaps([comma, first_end, second_end], [10, 10, 10], 0, 1710) == [first_end, second_end]
    first_end, comma, second_end, extra_pause = (60, 140), (287, 315), (550, 650), (720, 800)
    assert select_gaps([first_end, comma, second_end], [10, 10, 10], 0, 900) == [first_end, second_end]
    assert select_gaps([first_end, comma, second_end, extra_pause], [10, 10, 10], 0, 900) == [comma, second_end]
    line, gaps = "このアプリ、お正月に使えなくなります。", [(300, 340), (900, 960), (1200, 1260)]
    read = [(0.0, "Synthesize speech"), (3.4, "気だるくて"), (9.7, "この"), (9.9, "アプリ"), (10.4, "お正月に"), (11.0, "使えなくなります。")]
    assert find_head(read, gaps, line) == (900, 960)
    assert find_head(read + [(t + 5, w) for t, w in read[2:]], gaps, line) == (900, 960)   # read twice: the first one
    assert find_head([(t - 9.7, w) for t, w in read[2:]], gaps, line) is None              # starts with the script
    assert find_head(read[2:], gaps, line) == (900, 960)                                   # the English was not transcribed
    assert find_head([(9.2, "この")] + read[3:], gaps, line) == (900, 960)                 # word start inside the pause
    assert head_note(read, gaps, line).startswith("line 1 heard best at 9.7s") and head_note(read, gaps, line).endswith(", a pause next to it")
    assert head_note(read, [(300, 340)], line).endswith("NO pause next to it")
    lines2 = [line, "代わりは二つあります。"]
    once = [(9.7, "このアプリ"), (10.4, "お正月に使えなくなります。"), (12.6, "代わりは"), (13.2, "2つあります。")]
    twice, gaps2 = once + [(t + 6, w) for t, w in once], gaps + [(1480, 1560), (1800, 1860)]
    assert find_repeat(twice, gaps2, lines2, 960) == (1480, 1560)
    assert find_repeat(once, gaps2, lines2, 960) is find_repeat(once + twice[4:6], gaps2, lines2, 960) is find_repeat([], gaps2, lines2, 0) is None
    assert find_head(read[:2], gaps, line) is find_head([], gaps, line) is find_head(read, [(300, 340)], line) is None
    sys.exit(0)

import numpy as np

cfg = json.load(open(sys.argv[1], encoding="utf-8")); src, out = sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)


def readw(p):
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(axis=1).astype(np.int16)
    return x, sr


n = bad = 0
for gi, group in enumerate(cfg["lines"], 1):
    lines = [l for l in group.split("\n") if l.strip()]
    x, sr = readw(os.path.join(src, f"s{gi}.wav"))
    win = int(sr * 0.01); m = len(x) // win
    db = 20 * np.log10(np.sqrt((x[: m * win].astype(np.float32) / 32768).reshape(m, win).__pow__(2).mean(1)) + 1e-9)
    quiet = db < -40
    gaps, i = [], 0
    while i < m:
        j = i
        while j < m and quiet[j] == quiet[i]: j += 1
        if quiet[i] and i > 0 and j < m and (j - i) >= 12: gaps.append((i, j))
        i = j
    w = [len(re.sub(r"[、。「」 \s]", "", l)) for l in lines]; tot = sum(w)
    voiced = np.where(~quiet)[0]; a0, a1 = voiced[0], voiced[-1]
    words = hear_words(x, sr); head = find_head(words, gaps, lines[0]); begin, end = 0, len(x)
    if head:
        begin, a0, gaps = (head[0] + head[1]) // 2 * win, head[1], [g for g in gaps if g[0] > head[1]]
        print(f"HEAD: dropped the first {begin / sr:.1f}s (not in the script)")
    elif words: print(f"(nothing dropped at the start; first heard at {words[0][0]:.1f}s: {''.join(t for _, t in words)[:40]}; {head_note(words, gaps, lines[0])})")
    again = find_repeat(words, gaps, lines, a0)
    if again and sum(g[1] < again[0] for g in gaps) >= len(lines) - 1:
        end, a1, gaps = (again[0] + again[1]) // 2 * win, again[0], [g for g in gaps if g[1] < again[0]]
        print(f"REPEAT: dropped everything after {end / sr:.1f}s (the lines were read twice)")
    selected_gaps = select_gaps(gaps, w, a0, a1)
    bounds = [begin] + [(start + stop) // 2 * win for start, stop in selected_gaps] + [end]
    rate = (a1 - a0) * win / sr / tot   # seconds per character in this group
    for k, l in enumerate(lines):
        n += 1; seg = x[bounds[k]:bounds[k + 1]]
        with wave.open(os.path.join(out, f"s{n}.wav"), "wb") as o:
            o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(seg.tobytes())
        r = len(seg) / sr / max(w[k], 1) / rate
        note = []
        if w[k] >= 6 and not 0.6 < r < 1.7: note.append(f"speed x{r:.2f} vs the other lines")
        if k < len(selected_gaps) and selected_gaps[k][1] - selected_gaps[k][0] < 15: note.append("cut at a short pause")
        if note: bad += 1
        print(f"s{n}.wav {len(seg) / sr:.2f}s  {l}" + ("   CHECK: " + ", ".join(note) if note else ""))
if bad: print(f"{bad} line(s) to check"); sys.exit(3)
