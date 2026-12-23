"""Align narration to the script words.

usage: python -I align_words.py <clip_dir> [model=medium] [language code, default auto-detect]

Reads  <clip_dir>/audio/vo.wav (or vo_raw.*), <clip_dir>/script.txt
Writes <clip_dir>/timings.json  {"words": [...], "times": [[start,end], ...], "duration": s}   (backs up the old one)
Each SCRIPT word gets a time: matched to the speech recogniser's words (faster-whisper)
when they agree, interpolated by letter count between matched neighbours otherwise.
Prints how many words were matched vs interpolated, plus the worst gaps, so you can say so honestly.
"""
import sys, os, json, re, glob, difflib, shutil

clip = sys.argv[1]; model_name = sys.argv[2] if len(sys.argv) > 2 else 'medium'; lang = sys.argv[3] if len(sys.argv) > 3 else None
cands = [os.path.join(clip, 'audio', 'vo.wav')] + sorted(glob.glob(os.path.join(clip, 'audio', 'vo_raw.*')))
audio = next(p for p in cands if os.path.exists(p))
words = open(os.path.join(clip, 'script.txt'), encoding='utf8').read().split()
norm = lambda w: re.sub(r"[\W_]", "", w.lower())

from faster_whisper import WhisperModel
m = WhisperModel(model_name, device='cpu', compute_type='int8')
segs, info = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=False)
asr = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
dur = info.duration
A = [a[0] for a in asr]; S = [norm(w) for w in words]
sm = difflib.SequenceMatcher(None, S, A, autojunk=False)
t = [None] * len(S)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        for k in range(i2 - i1): t[i1 + k] = [asr[j1 + k][1], asr[j1 + k][2]]
    elif tag == 'replace' and (i2 - i1) == (j2 - j1):        # same count, spelled differently: trust position
        for k in range(i2 - i1):
            if difflib.SequenceMatcher(None, S[i1 + k], A[j1 + k]).ratio() >= 0.5: t[i1 + k] = [asr[j1 + k][1], asr[j1 + k][2]]
matched = sum(x is not None for x in t)
# interpolate the rest by letter count between known neighbours
i = 0
while i < len(t):
    if t[i] is None:
        j = i
        while j < len(t) and t[j] is None: j += 1
        lo = t[i - 1][1] if i > 0 else 0.0
        hi = t[j][0] if j < len(t) else dur
        wts = [max(2, len(S[k])) for k in range(i, j)]; tot = sum(wts); c = lo
        for k, wgt in zip(range(i, j), wts):
            d = (hi - lo) * wgt / tot; t[k] = [round(c, 3), round(c + d, 3)]; c += d
        i = j
    else: i += 1
for k in range(1, len(t)):                                   # monotone, no overlaps
    if t[k][0] < t[k - 1][1]: t[k][0] = t[k - 1][1]
    if t[k][1] < t[k][0] + 0.05: t[k][1] = t[k][0] + 0.05
out = os.path.join(clip, 'timings.json')
if os.path.exists(out) and not os.path.exists(out + '.bak'): shutil.copy(out, out + '.bak')
json.dump(dict(words=words, times=[[round(a, 3), round(b, 3)] for a, b in t], duration=round(dur, 3)), open(out, 'w', encoding='utf8'))
print(f'audio={os.path.basename(audio)} dur={dur:.2f}s words={len(words)} matched={matched} interpolated={len(words)-matched}')
for w, (a, b) in zip(words, t): print(f'  {a:6.2f}-{b:6.2f}  {w}')
