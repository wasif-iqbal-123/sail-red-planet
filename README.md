# This is meant to evaluate the taste of Gpt-6.3 Astra and its native audio-understanding abilities

# Sail | Red Planet

Two unofficial orchestral remixes of AWOLNATION's *Sail*, inspired by the *For All Mankind* season 5 trailer.

| Mix | Duration | 320 kbps MP3 | 24-bit WAV |
| --- | --- | --- | --- |
| V5 Epic | 2:14 | [MP3](masters/Sail%20-%20Red%20Planet%20V5%20Epic.mp3) | [WAV](masters/Sail%20-%20Red%20Planet%20V5%20Epic.wav) |
| V6 Extended Vocal | 3:18 | [MP3](masters/Sail%20-%20Red%20Planet%20V6%20Extended%20Vocal.mp3) | [WAV](masters/Sail%20-%20Red%20Planet%20V6%20Extended%20Vocal.wav) |

Both mixes run at 120 BPM in E-flat minor and use 44.1 kHz stereo audio. The original exports in `masters/` are the reference copies. All assets are regular Git files.

## Restore

Clone the repository or extract its entire ZIP. Use 64-bit Python 3.13 and run these commands in PowerShell from the repository root.

```powershell
python verify.py
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe render.py v5
.\.venv\Scripts\python.exe render.py v6
```

Run verification before editing. Omitting the version renders V6. Rendering writes a new WAV and MP3 to `output/` and leaves the masters intact. The MP3 encoder copies the tags from the archived MP3. Dependency installation needs internet access. Rendering runs locally on CPU with the prepared stems. Minor rounding differences can occur between systems.

## Edit the arrangement

- `project/v5.py` and `project/v6.py` contain the score, synthesis, percussion cues, vocal edits and mastering. The final V6 vocal adjustment lowers the vocals another 2 dB while retaining the V5 backing gain.
- `project/grid.wav` is the isolated vocal aligned to 120 BPM. `project/drums.wav` contains percussion from the supplied For All Mankind season 5 trailer. Timing in the cue list starts 0.6 seconds into the master.
- `project/bank/` holds 77 instrument samples. The prepared stems and samples replace the need to repeat separation or retrieve the original video.

## Credits

Unofficial remix of Sail by AWOLNATION. Vocal source [10th Anniversary audio](https://www.youtube.com/watch?v=5SiJg43j2nk). Drum accents from the Apple TV trailer supplied for this project. [Piano reference](https://pianoletternotes.blogspot.com/2017/10/sail-by-awolnation.html).

[Salamander Grand Piano V2](https://github.com/Tonejs/audio/tree/master/salamander) by Alexander Holm, retuned by Markus Fiedler, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Orchestral samples from [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) by Versilian Studios. Samples were trimmed, transposed, filtered and layered.

## AI Contributors

This project was developed with assistance from [ChatGPT](https://chatgpt.com/) and [Codex](https://github.com/codex).
