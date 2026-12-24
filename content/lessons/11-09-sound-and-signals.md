---
id: 11.9
title: Sound and signals
summary: Make sounds from numbers, find the notes in them, and take away what you don't want to hear.
before: NumPy (lessons 9.1 and 9.2) and charts (lesson 9.10)
related: 4.5, 9.1, 9.10, 11.7
source: GE141 | Think DSP - Digital Signal Processing in Python | Allen B. Downey | Chapter 1: Sounds and signals, and chapter 2: Harmonics | https://greenteapress.com/thinkdsp/html/thinkdsp002.html
source: GE089 | PySDR: A Guide to SDR and DSP using Python | Marc Lichtman | Filters, and Frequency Domain | https://pysdr.org/content/filters.html
---

## What it is and when to use it

A sound is air that trembles. A microphone measures the pressure of the air, 44,100 times per second, and writes down the numbers. So for Python, a sound is an array. The same goes for every other **signal**: a heartbeat, the vibration of a machine, the temperature outside, a radio wave.

With such an array, you can ask questions. Which notes are in there? Is there a hum in this recording? When does the heart beat? And you can make sounds yourself, too.

## Set it up

```still "In your virtual environment"
python -m pip install numpy scipy matplotlib
```

The examples run here. If a program makes a `.wav` file, you can **listen to it** below the output, after you press Run. Turn your volume down a bit first.

## How it works

| Word | What it means |
|---|---|
| sample | one measurement |
| sample rate | how many per second: 44,100 for music |
| frequency | how many waves per second, in hertz (Hz): the pitch |
| amplitude | how high the waves are: the loudness |
| spectrum | how much of each frequency there is |

The note A that orchestras tune to has 440 Hz. One octave higher is twice as many: 880 Hz.

A sample rate of 44,100 can only hold frequencies up to half of that, 22,050 Hz. That's enough, because we don't hear higher ones anyway.

## Examples

### Make a tone

```python "440 waves per second"
import wave

import matplotlib.pyplot as plt
import numpy as np

RATE = 44_100

def tone(frequency, seconds, loudness=0.3):
    t = np.arange(int(seconds * RATE)) / RATE
    fade = np.minimum(1, np.minimum(t, seconds - t) / 0.02)      # softly in and out, or it clicks
    return loudness * fade * np.sin(2 * np.pi * frequency * t)

def save(name, sound):
    """Sound between -1 and 1, as a wav file."""
    numbers = (np.clip(sound, -1, 1) * 32767).astype("<i2")
    with wave.open(name, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(numbers.tobytes())

a = tone(440, 1)
save("a.wav", a)
print(len(a), "samples, highest", a.max().round(2))

piece = slice(10_000, 10_441)
plt.figure(figsize=(6, 2.6))
plt.plot(np.arange(441) / 44.1, a[piece])
plt.xlabel("milliseconds")
plt.tight_layout()
plt.show()
```
```output
44100 samples, highest 0.3
```

In 10 milliseconds, you see 4.4 waves. A wav file holds whole numbers of two bytes, from -32768 to 32767. That's why the values are multiplied, and written as `<i2`: integers of 2 bytes.

### Which notes are in it?

The **Fourier transform** takes a sound apart into pure tones. In NumPy, that's `np.fft.rfft`.

```python "Take a chord apart"
import matplotlib.pyplot as plt
import numpy as np

RATE = 44_100
t = np.arange(RATE) / RATE
rng = np.random.default_rng(5)
chord = sum(np.sin(2 * np.pi * f * t) for f in [262, 330, 392]) + rng.normal(0, 1, len(t))

strength = np.abs(np.fft.rfft(chord)) / len(chord) * 2
frequency = np.fft.rfftfreq(len(chord), 1 / RATE)

strongest = np.sort(frequency[np.argsort(strength)[-3:]])
print("the strongest:", strongest, "Hz")

figure, (above, below) = plt.subplots(2, 1, figsize=(6, 4))
above.plot(t[:1000], chord[:1000], linewidth=0.8)
above.set_title("the sound: a mess")
below.plot(frequency[:600], strength[:600])
below.set_title("the spectrum: three notes")
below.set_xlabel("Hz")
plt.tight_layout()
plt.show()
```
```output
the strongest: [262. 330. 392.] Hz
```

Those are the notes C, E and G. In the sound itself you can't see them, because there's as much noise as music. In the spectrum they stick out. The longer the piece you look at, the more precisely you can tell the frequencies: with one second, to 1 Hz.

### Take something away

A **filter** lets some frequencies through, and stops others. A *low-pass* filter keeps what's low, and a *high-pass* filter what's high. A *notch* takes out one frequency, such as the 50 Hz hum of the mains.

```python "Get rid of the hum"
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

RATE = 500                                        # a heart monitor doesn't need more
t = np.arange(4 * RATE) / RATE
heart = sum(np.exp(-((t - at) / 0.02) ** 2) for at in [0.5, 1.32, 2.16, 2.95, 3.8])
measured = heart + 0.6 * np.sin(2 * np.pi * 50 * t) + 0.3 * np.sin(2 * np.pi * 0.3 * t)

b, a = signal.iirnotch(50, Q=5, fs=RATE)
no_hum = signal.filtfilt(b, a, measured)
steady = signal.butter(2, 1, btype="highpass", fs=RATE, output="sos")
clean = signal.sosfiltfilt(steady, no_hum)

peaks, _ = signal.find_peaks(clean, height=0.4, distance=0.4 * RATE)
print("beats at", t[peaks].round(2))
print("heart rate:", round(60 / np.diff(t[peaks]).mean()), "per minute")

figure, (above, below) = plt.subplots(2, 1, figsize=(6, 4), sharex=True)
above.plot(t, measured, linewidth=0.7)
above.set_title("measured")
below.plot(t, clean)
below.plot(t[peaks], clean[peaks], "o")
below.set_title("without hum, and without going up and down")
below.set_xlabel("seconds")
plt.tight_layout()
plt.show()
```
```output
beats at [0.5  1.32 2.16 2.95 3.8 ]
heart rate: 73 per minute
```

`filtfilt` goes over it twice, forwards and backwards. Otherwise the filter would shift everything a bit to the right, and the beats would come too late. That only works afterwards, not live.

### A realistic one: write a tune, and read it back

```python "From notes to sound, and from sound to notes"
import wave

import numpy as np

RATE = 22_050
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def frequency(note):
    """"A4" is 440 Hz. Each of the 12 steps in an octave is the same factor."""
    name, octave = note[:-1], int(note[-1])
    steps = NAMES.index(name) - 9 + 12 * (octave - 4)
    return 440 * 2 ** (steps / 12)

def name_of(hertz):
    steps = round(12 * np.log2(hertz / 440)) + 9 + 12 * 4
    return NAMES[steps % 12] + str(steps // 12)

def play(note, seconds):
    t = np.arange(int(seconds * RATE)) / RATE
    waves = sum(np.sin(2 * np.pi * frequency(note) * n * t) / n**2 for n in range(1, 6))
    return 0.4 * waves * np.exp(-3 * t) * np.minimum(1, t / 0.01)

def listen(sound, seconds):
    """Cuts the sound into pieces, and finds the strongest frequency in each."""
    size = int(seconds * RATE)
    notes = []
    for start in range(0, len(sound) - size + 1, size):
        piece = sound[start:start + size] * np.hanning(size)
        strength = np.abs(np.fft.rfft(piece))
        notes.append(name_of(np.fft.rfftfreq(size, 1 / RATE)[strength.argmax()]))
    return notes

tune = ["E4", "E4", "F4", "G4", "G4", "F4", "E4", "D4", "C4", "C4", "D4", "E4", "E4", "D4", "D4"]
sound = np.concatenate([play(note, 0.35) for note in tune])
with wave.open("tune.wav", "wb") as file:
    file.setparams((1, 2, RATE, 0, "NONE", ""))
    file.writeframes((sound * 32767).astype("<i2").tobytes())

heard = listen(sound, 0.35)
print(*heard)
print("all right:", heard == tune)
```
```output
E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4 D4 D4
all right: True
```

- A real instrument doesn't make one pure tone. It also makes 2, 3 and 4 times that frequency, more softly: the **overtones**. They make the difference between a flute and a violin. Change the `n**2`, and listen.
- `np.hanning` lets each piece begin and end softly. Without it, the sharp edges give extra frequencies that aren't there.

> **Try this:** write a tune of your own. The names go from `C` to `B`, and the number is the octave.

## Common mistakes

### Far too loud, or a terrible noise

If the numbers go above 1, they don't fit in the file any more, and they jump from high to low. That sounds awful. Use `np.clip`, and look at `sound.max()` before you play anything.

### Frequencies that aren't there

Record a tone of 700 Hz with 1000 samples per second, and you'll find 300 Hz. The samples are too far apart to follow the wave. This is called **aliasing**. Your sample rate must be more than twice the highest frequency.

### Not knowing the sample rate

An array has no time in it. The same numbers with another rate are a different tone. So always keep the rate together with the sound.

## Exercises

::: exercise loudness "Where is it quiet?"
Write `quiet_parts(sound, rate, limit)`. Cut the sound into pieces of 0.1 second (a rest at the end doesn't count). The loudness of a piece is the square root of the average of the squares. Return a list with the begin times, in seconds and rounded to 1 decimal, of the pieces that are quieter than `limit`.

```starter
import numpy as np

def quiet_parts(sound, rate, limit):
    return []

rate = 1000
t = np.arange(rate) / rate
sound = np.sin(2 * np.pi * 50 * t) * (t > 0.3)
print(quiet_parts(sound, rate, 0.1))
```
hint: `size = rate // 10`, and `sound[:n * size].reshape(n, size)` gives a row for each piece.
hint: `np.sqrt((pieces ** 2).mean(axis=1))`
```solution
import numpy as np

def quiet_parts(sound, rate, limit):
    size = rate // 10
    count = len(sound) // size
    pieces = np.asarray(sound, dtype=float)[:count * size].reshape(count, size)
    loudness = np.sqrt((pieces ** 2).mean(axis=1))
    return [round(float(i) / 10, 1) for i in np.flatnonzero(loudness < limit)]

rate = 1000
t = np.arange(rate) / rate
sound = np.sin(2 * np.pi * 50 * t) * (t > 0.3)
print(quiet_parts(sound, rate, 0.1))
```

```tests
_t = np.arange(1000) / 1000
_s = np.sin(2 * np.pi * 50 * _t)
# Silence at the start
assert quiet_parts(_s * (_t >= 0.3), 1000, 0.1) == [0.0, 0.1, 0.2], f"The first 0.3 seconds are silent. I got {quiet_parts(_s * (_t >= 0.3), 1000, 0.1)}."
# Nothing quiet
assert quiet_parts(_s, 1000, 0.1) == [], "This sound goes on all the time, also when the wave passes through zero."
# The limit: a sine has 0.707 of its height
assert quiet_parts(_s, 1000, 0.70) == [] and len(quiet_parts(_s, 1000, 0.71)) == 10, "The loudness of a sine with height 1 is 0.707."
# A rest at the end, and another rate
assert quiet_parts(np.zeros(850), 2000, 0.5) == [0.0, 0.1, 0.2, 0.3], "850 samples at 2000 per second are 4 whole pieces, and a rest."
# Whole numbers
assert quiet_parts(np.array([300, -300] * 100, dtype=np.int16), 1000, 299) == [], "With int16 numbers, 300 * 300 doesn't fit. Make floats of them first."
```
```wrong
import numpy as np

def quiet_parts(sound, rate, limit):
    size = rate // 10
    return [round(i / 10, 1) for i in range(len(sound) // size) if abs(sound[i * size:(i + 1) * size].mean()) < limit]
```
:::

::: exercise find-tone "The strongest tone"
Write `strongest(sound, rate)`, which returns the frequency with the most strength, in Hz, as a float. Don't count the average of the sound (that's frequency 0): many recordings don't lie neatly around zero.

```starter
import numpy as np

def strongest(sound, rate):
    return 0.0

t = np.arange(8000) / 8000
print(strongest(np.sin(2 * np.pi * 440 * t), 8000))
```
hint: `np.abs(np.fft.rfft(sound))` and `np.fft.rfftfreq(len(sound), 1 / rate)`.
hint: Take away the average first: `sound - sound.mean()`.
```solution
import numpy as np

def strongest(sound, rate):
    sound = np.asarray(sound, dtype=float)
    strength = np.abs(np.fft.rfft(sound - sound.mean()))
    return float(np.fft.rfftfreq(len(sound), 1 / rate)[strength.argmax()])

t = np.arange(8000) / 8000
print(strongest(np.sin(2 * np.pi * 440 * t), 8000))
```

```tests
_t = np.arange(8000) / 8000
# One tone
assert strongest(np.sin(2 * np.pi * 440 * _t), 8000) == 440, f"I got {strongest(np.sin(2 * np.pi * 440 * _t), 8000)}."
# Two tones
assert strongest(np.sin(2 * np.pi * 300 * _t) + 2 * np.sin(2 * np.pi * 900 * _t), 8000) == 900, "The tone of 900 Hz is twice as strong."
# Not around zero
assert strongest(5 + 0.1 * np.sin(2 * np.pi * 100 * _t), 8000) == 100, "Frequency 0, the average, doesn't count."
# Half a second, and another rate
assert strongest(np.sin(2 * np.pi * 50 * np.arange(500) / 1000), 1000) == 50, f"With 1000 samples per second I got {strongest(np.sin(2 * np.pi * 50 * np.arange(500) / 1000), 1000)}."
```
```wrong
import numpy as np

def strongest(sound, rate):
    return float(np.abs(np.fft.rfft(sound)).argmax())
```
:::

## Where to go next

- Record yourself with your phone, save it as wav, and look at the spectrum. `scipy.io.wavfile.read` opens the file.
- *Think DSP* goes on with noise, echo and compressing sound. *PySDR* does the same for radio waves, with a USB receiver of a few euros.
- For music there's the package `librosa`, which finds the beat and the notes.
