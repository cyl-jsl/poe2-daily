"""合成過濾器用的可愛音效（非人聲、原創），輸出 jin-cute-*.wav。

用法：python -m sound.synth [輸出資料夾]（沒指定就放進遊戲的過濾器資料夾；需要 numpy；平常更新過濾器用不到這支）
"""
import os
import sys
import wave

import numpy as np

SR = 44100


def t_axis(sec):
    return np.arange(int(SR * sec)) / SR


def soften(x, attack=0.003, release=0.02):
    """頭尾淡入淡出，避免爆音。"""
    a, r = int(SR * attack), int(SR * release)
    x[:a] *= np.linspace(0, 1, a)
    x[-r:] *= np.linspace(1, 0, r)
    return x


def tone(freq, sec, partials, decay):
    """敲擊類音色：partials 是 (倍頻, 強度, 衰減倍率)。"""
    t = t_axis(sec)
    return soften(sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * decay * d) for m, a, d in partials))


def musicbox(freq, sec=0.6):
    return tone(freq, sec, [(1, 1, 1), (2, .35, 1.6), (4.1, .18, 3)], 7)


def marimba(freq, sec=0.25):
    return tone(freq, sec, [(1, 1, 1), (3.9, .25, 3)], 16)


def bell(freq, sec=0.4):
    return tone(freq, sec, [(1, 1, 1), (2.76, .5, 1.5), (5.4, .25, 2.5)], 11)


def glide(f0, f1, sec, decay, vibrato=0.0):
    """音高滑動：水滴、啾啾聲。"""
    t = t_axis(sec)
    f = f0 * (f1 / f0) ** (t / sec) * (1 + vibrato * np.sin(2 * np.pi * 28 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return soften((np.sin(ph) + .25 * np.sin(2 * ph)) * np.exp(-t * decay))


def seq(*notes):
    """notes 是 (開始秒數, 聲音, 強度)，疊成一段。"""
    out = np.zeros(max(int(SR * s) + len(x) for s, x, _ in notes))
    for s, x, g in notes:
        i = int(SR * s)
        out[i:i + len(x)] += x * g
    return out


C5, E5, G5, A5, C6, D6, E6, G6, A6, C7, E7, G7 = (
    523.25, 659.25, 783.99, 880.0, 1046.5, 1174.7, 1318.5, 1568.0, 1760.0, 2093.0, 2637.0, 3136.0)



def pad(freqs, sec, attack=0.25):
    """柔和的和弦底：每個音疊兩個微微走音的正弦，聽起來較寬。"""
    t = t_axis(sec)
    x = sum(np.sin(2 * np.pi * f * d * t) for f in freqs for d in (.997, 1.003)) / len(freqs)
    return soften(x * np.minimum(t / attack, 1) * np.exp(-t * 1.6), release=.2)


def boom(freq, sec=0.9):
    """低音鼓：給貴重音效重量。"""
    t = t_axis(sec)
    ph = 2 * np.pi * np.cumsum(freq * (1 + 1.5 * np.exp(-t * 30))) / SR
    return soften((np.sin(ph) + .3 * np.sin(2 * ph)) * np.exp(-t * 5))


def twinkle(sec, count, seed):
    """高處隨機灑落的亮粉。"""
    rng = np.random.default_rng(seed)
    return seq(*[(s, musicbox(f, .35), g) for s, f, g in zip(
        np.sort(rng.uniform(0, sec, count)), rng.choice([C7, E7, G7, 2 * C7], count), rng.uniform(.3, 1, count))])


# 主題：洞穴裡愛撿寶的小生物，哼著 G-A-C-E-G 這段旋律。越貴重，哼得越完整。
# 全部用同一組五聲音階，大量掉落疊在一起也會是和弦，不會打架。
MOTIF = [(0, G5), (.08, A5), (.16, C6), (.28, E6), (.40, G6)]  # (秒, 音)，短短長的節奏


def drop(freq, sec=.1, decay=18):
    """落在音階上的水滴：滑進目標音，再用木琴輕點出音高。"""
    return seq((0, glide(freq * .55, freq, sec, decay), 1), (sec * .45, marimba(freq, .12), .45))


def happy():
    """小生物開心的叫聲，整套的招牌。"""
    return seq((0, glide(1100, 2100, .11, 6, .03), 1), (.13, glide(1300, 2500, .13, 6, .03), 1))


def swell(freqs, sec=.55):
    """倒放的八音盒：由遠而近吸進來。"""
    return soften(sum(musicbox(f, sec) for f in freqs)[::-1].copy() / len(freqs), attack=.05, release=.01)


def sing(notes, sound, gain=1.0, octave=1.0, at=0.0):
    return [(at + s, sound(f * octave), gain) for s, f in notes]


def box(f):
    return musicbox(f, .9)


SOUNDS = {
    # 魔鏡：旋律唱到頂，再像照鏡子一樣倒著唱回來；前後各有一段倒放的吸氣聲
    "mirror": lambda: seq((0, swell([C5, G5, E6]), .7), (.5, boom(65.4), .9), (.5, pad([C5, E5, G5], 2.6), .45),
                          *sing(MOTIF, box, at=.5), (1.02, musicbox(C7, 1.0), 1),
                          *[(1.24 + (.40 - s), box(f * 2), .55) for s, f in MOTIF],
                          (1.72, boom(98), .6), (1.72, musicbox(C6, 1.2), .9), (1.3, twinkle(1.3, 12, 1), .25)),
    # 大獎：第一下就要認得出來；完整旋律、高八度回應，最後小生物忍不住叫出來
    "epic-s": lambda: seq((0, boom(65.4), 1), (0, bell(C6, .8), .7), (0, pad([C5 / 2, G5 / 2, C5, E5], 2.2, .08), .6),
                          *sing(MOTIF, box, .95, 1, .06), (.62, boom(98), .8), (.62, musicbox(C7, 1.1), 1),
                          (.62, musicbox(E7, 1.1), .6), (.62, bell(C6, .8), .6), (.7, twinkle(.9, 9, 2), .28),
                          (1.25, happy(), .4)),
    # 高價：旋律完整，但停在 G，留一點「還有更大的」
    "epic-a": lambda: seq((0, boom(98, .6), .7), (0, pad([C5 / 2, G5 / 2], 1.3, .06), .45),
                          (0, bell(G5, .5), .5), *sing(MOTIF, box, .9)),
    # 今天行情值得撿：哼前四個音
    "sparkle": lambda: seq((0, pad([C5, G5], .9, .1), .3), *sing(MOTIF[:4], lambda f: musicbox(f, .5), 1, 2),
                           (.28, musicbox(E7, .4), .3)),
    # 可能值錢：停在不穩定的 D，小生物歪頭「嗯？」
    "question": lambda: seq((0, marimba(G5), 1), (.12, marimba(D6, .35), 1), (.12, musicbox(2 * D6, .4), .2),
                            (.30, glide(900, 1500, .12, 8, .02), .35)),
    "chirp": happy,
    # 背景：旋律的碎片
    "drop-b": lambda: seq((0, drop(G5), 1), (.08, drop(C6, .11), 1)),
    "drop-c": lambda: drop(C6, .11),
    "drop-d": lambda: drop(G5, .07, 26),
    "bell-high": lambda: seq((0, bell(G6), 1), (.09, bell(C7), .9)),
    "bell": lambda: bell(G6, .3),
    "tok": lambda: tone(E5, .1, [(1, 1, 1), (2.7, .4, 1.5)], 45),
    "xylo": lambda: seq((0, marimba(G5, .2), 1), (.07, marimba(A5, .22), 1)),
    # 低價傳奇：往下掉的兩個音，小小的失望
    "xylo-low": lambda: seq((0, marimba(E5, .12), .8), (.09, glide(C5, C5 * .84, .16, 12), .8)),
    "dingdong": lambda: seq((0, musicbox(E6, .5), 1), (.2, musicbox(C6, .6), 1)),
}

# 空間感：(殘響比例, 殘響秒數, 左右回音強度, 回音間隔秒)。越貴重越大越遠，常掉的幾乎是乾的。
SPACE = {
    "mirror": (.55, 3.2, .45, .23), "epic-s": (.50, 2.6, .40, .19), "epic-a": (.42, 1.8, .32, .16),
    "sparkle": (.36, 1.3, .28, .14), "question": (.32, 1.0, .25, .15), "chirp": (.30, .9, .25, .13),
    "dingdong": (.26, .9, 0, 0), "bell-high": (.24, .8, .15, .12), "drop-b": (.20, .5, .12, .10),
    "bell": (.16, .5, 0, 0), "xylo": (.15, .4, 0, 0), "drop-c": (.10, .25, 0, 0), "xylo-low": (.08, .2, 0, 0),
}


def convolve(x, h):
    n = len(x) + len(h) - 1
    m = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]


def spacious(x, wet, sec, echo, gap):
    """單聲道 -> 立體聲：左右交替的回音，加上左右不同的殘響。"""
    if echo:
        g = int(SR * gap)
        lr = np.zeros((2, len(x) + 4 * g))
        lr[:, :len(x)] += x
        for k in range(1, 5):
            lr[k % 2, k * g:k * g + len(x)] += x * echo ** k
            lr[1 - k % 2, k * g:k * g + len(x)] += x * echo ** k * .35
    else:
        lr = np.stack([x, x])
    n, pre = int(SR * sec), int(SR * .018)  # 18 毫秒預延遲，主音才清楚
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    out = []
    for ch in lr:
        noise = rng.standard_normal(n)
        dark = np.convolve(noise, np.ones(8) / 8, "same") * 2.2  # 尾巴漸暗，像真的空間
        mix = np.exp(-t / sec * 4)
        h = (noise * mix * .5 + dark * (1 - mix * .5)) * np.exp(-6.9 * t / sec)
        h = np.concatenate([np.zeros(pre), h / np.sqrt((h * h).sum())])
        r = convolve(ch, h)
        r *= np.sqrt((x * x).sum() / max((r * r).sum(), 1e-12))
        y = np.zeros(len(r))
        y[:len(ch)] += ch * (1 - wet * .4)
        out.append(y + r * wet * 1.3)
    y = np.stack(out)
    f = int(SR * min(.15, sec / 4))
    y[:, -f:] *= np.linspace(1, 0, f)
    return y


def loud(x):
    """最響的 50 毫秒的 RMS（左右平均）。"""
    x = np.sqrt((x * x).mean(axis=0))
    w = min(len(x), SR // 20)
    return np.sqrt(np.convolve(x * x, np.ones(w) / w, "valid").max())


def limit(x, knee=.5, top=.89):
    """柔性限幅：超過 knee 的峰值圓滑地壓到 top 以下，不爆音。"""
    a = np.abs(x)
    return np.where(a > knee, np.sign(x) * (knee + (top - knee) * np.tanh((a - knee) / (top - knee))), x)


def main(out):
    for name, make in SOUNDS.items():
        x = make()
        x = spacious(x, *SPACE[name]) if name in SPACE else np.stack([x, x])
        target = -6.5 if name in ("mirror", "epic-s") else -8  # 大獎再響一點，其餘統一，層次交給過濾器
        for _ in range(3):
            x = limit(x * 10 ** (target / 20) / loud(x))
        path = os.path.join(out, f"jin-cute-{name}.wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x.T * 32767).astype("<i2").tobytes())
        print(f"{name}: {x.shape[1] / SR:.2f}s loud={20 * np.log10(loud(x)):.1f}dB peak={20 * np.log10(np.abs(x).max()):.1f}dB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    else:
        from filter import game
        folder = game.filter_dir()
    if not os.path.isdir(folder):
        sys.exit(f"找不到資料夾：{folder}\n請先開過一次遊戲，或自己指定資料夾：python -m sound.synth <資料夾>")
    main(folder)
    print(f"音效已放進：{folder}")
