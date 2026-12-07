"""Original calm music bed: soft pads + gentle piano-like arpeggio, no drums."""
import hashlib
import numpy as np
import soundfile as sf

PROGS = [
    [[57, 64, 69, 72], [53, 60, 65, 69], [48, 55, 64, 67], [55, 62, 67, 71]],   # Am F C G
    [[48, 55, 64, 67], [55, 62, 67, 71], [57, 64, 69, 72], [53, 60, 65, 69]],   # C G Am F
    [[50, 57, 62, 65], [55, 62, 67, 71], [48, 55, 64, 67], [53, 60, 65, 69]],   # Dm G C F
]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def make(path, dur, seed="x", sr=48000):
    k = int(hashlib.md5(str(seed).encode()).hexdigest(), 16)
    prog = PROGS[k % len(PROGS)]
    bpm = 72 + (k % 3) * 6
    beat = 60 / bpm
    bar = beat * 4
    t = np.arange(int(sr * dur)) / sr
    out = np.zeros_like(t)
    for i in range(int(dur / bar) + 1):
        s, e = int(i * bar * sr), min(int((i + 1) * bar * sr), len(t))
        if s >= len(t):
            break
        seg = t[s:e] - t[s]
        env = np.minimum(1, seg / 1.2) * np.minimum(1, (bar - seg) / 1.0)
        chord = prog[i % 4]
        for m in chord:  # warm pad
            f = hz(m - 12)
            out[s:e] += env * (np.sin(2 * np.pi * f * seg) + 0.25 * np.sin(2 * np.pi * 2.003 * f * seg)) * 0.035
        arp = [chord[1], chord[2], chord[3], chord[2]] * 2  # piano-ish arpeggio on 8ths
        for j, m in enumerate(arp):
            ps = s + int(j * beat / 2 * sr)
            pe = min(ps + int(1.6 * sr), len(t))
            if ps >= e:
                break
            ss = np.arange(pe - ps) / sr
            f = hz(m)
            note = (np.sin(2 * np.pi * f * ss) + 0.35 * np.sin(2 * np.pi * 2 * f * ss) + 0.12 * np.sin(2 * np.pi * 3 * f * ss))
            out[ps:pe] += note * np.exp(-ss * 3.2) * np.minimum(1, ss / 0.004) * 0.05
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2.0)
    out *= fade
    out = out / (np.max(np.abs(out)) + 1e-9) * 0.5
    sf.write(path, np.stack([out, out], 1), sr)


if __name__ == "__main__":
    import sys
    make(sys.argv[1], float(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "x")
