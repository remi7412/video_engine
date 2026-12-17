import math
import os
import random
import struct
import wave

os.makedirs("public/sfx", exist_ok=True)
SAMPLE_RATE = 44100


def save_wav(path, samples):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = b"".join(
            struct.pack("<h", max(-32767, min(32767, int(s * 32767))))
            for s in samples
        )
        wf.writeframes(frames)


# 1. Crisp UI Pop (120ms pitch drop)
pop_samples = []
pop_len = int(SAMPLE_RATE * 0.12)
for i in range(pop_len):
    t = i / SAMPLE_RATE
    env = math.exp(-t * 38)
    freq = 520 - (340 * (i / pop_len))
    pop_samples.append(0.7 * env * math.sin(2 * math.pi * freq * t))
save_wav("public/sfx/pop.wav", pop_samples)

# 2. Smooth Air Whoosh (350ms bandpass-filtered noise swell)
whoosh_samples = []
whoosh_len = int(SAMPLE_RATE * 0.35)
prev = 0.0
for i in range(whoosh_len):
    t = i / whoosh_len
    env = math.sin(math.pi * t) ** 1.8
    alpha = 0.06 + 0.22 * math.sin(math.pi * t)
    noise = random.uniform(-1.0, 1.0)
    prev = prev + alpha * (noise - prev)
    whoosh_samples.append(0.65 * env * prev)
save_wav("public/sfx/whoosh.wav", whoosh_samples)

print("Created public/sfx/pop.wav and public/sfx/whoosh.wav")