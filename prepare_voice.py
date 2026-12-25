# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy>=2"]
# ///
"""Turn a recording of your voice into a qwen3_clone reference: 24 kHz mono WAV, edge silence trimmed, peak at -3 dBFS."""

import argparse
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

RATE = 24000
FRAME_S = 0.05


def main() -> None:
    """main decodes the recording, trims and normalizes it, writes the WAV, and prints its length and noise level."""
    parser = argparse.ArgumentParser(prog="prepare_voice.py", description=__doc__)
    parser.add_argument("recording", type=Path, help="any file afconvert reads, such as a Voice Memos .m4a")
    parser.add_argument("output", type=Path, nargs="?", default=Path("voices/me.wav"))
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        decoded = Path(tmp) / "decoded.wav"
        subprocess.run(
            ["afconvert", "-f", "WAVE", "-d", f"LEI32@{RATE}", "-c", "1", str(args.recording), str(decoded)], check=True
        )
        with wave.open(str(decoded)) as f:
            audio = np.frombuffer(f.readframes(f.getnframes()), dtype="<i4").astype(np.float64) / 2**31

    hop = int(FRAME_S * RATE)
    rms = np.sqrt(np.mean(audio[: len(audio) // hop * hop].reshape(-1, hop) ** 2, axis=1))
    floor, speech = np.percentile(rms, 10), np.percentile(rms, 95)
    voiced = np.nonzero(rms > max(floor * 4, speech / 30))[0]
    start = max(0, int((voiced[0] * FRAME_S - 0.15) * RATE))
    end = min(len(audio), int(((voiced[-1] + 1) * FRAME_S + 0.25) * RATE))
    clip = audio[start:end] - np.mean(audio[start:end])
    clipped = int(np.sum(np.abs(audio) >= 0.999))
    clip *= 10 ** (-3 / 20) / np.max(np.abs(clip))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(args.output), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((clip * 32767).astype("<i2").tobytes())
    print(
        f"wrote {args.output}: {len(clip) / RATE:.1f} s, speech {20 * np.log10(speech / max(floor, 1e-9)):.0f} dB "
        f"above the noise floor, {clipped} clipped samples"
    )
    print(f"next: write the exact words of the clip to {args.output.with_suffix('.txt')}")


if __name__ == "__main__":
    main()
