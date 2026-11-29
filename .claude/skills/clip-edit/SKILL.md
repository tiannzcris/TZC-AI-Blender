---
name: clip-edit
description: Mag-edit ng video clips gamit ang ffmpeg - ffprobe (alamin ang resolution, fps, haba), putulin (trim), pagdugtungin (concat), i-resize o i-crop sa 1920x1080 o 1080x1920 (may blur background), i-normalize ang audio (loudnorm), maglagay ng voice over at music (may ducking), at captions (SRT). Use when the user asks to cut, trim, join, combine, resize, crop, convert to vertical/TikTok, add audio or music, fix volume, or burn subtitles.
---
<!-- GENERATED mula sa skills/clip-edit/SKILL.md ng tools/sync_skills.py. Huwag i-edit dito: i-edit ang skills/clip-edit/SKILL.md, tapos patakbuhin ang: uv run --python 3.12 tools/sync_skills.py -->

# Clip edit (ffmpeg)

Kailangan ang `ffmpeg` at `ffprobe` (tingnan ang `uv run --python 3.12 tools/check.py`; install: `docs/SETUP.md`).

## Rules
- **Huwag galawin ang originals** (hal. `Clips-Recording/`, `tiktok-reference-video/`). Isulat ang output sa `<Project>/renders/` (o `renders/work/` para sa intermediate files).
- **Laging quotes** sa paths: may space at panaklong ang filenames (hal. `"Crim1 (1).mp4"`).
- Huwag ilagay ang mukha o pangalan ng tao sa naka-commit na file (renders at screenshots ay ignored; ganoon pa rin dapat).
- Standard output: **H.264 + AAC, 30 fps, yuv420p, 48 kHz**, para tugma sa Blender renders at sa social media.

## 1. Alamin muna ang clip
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:format=duration -of csv=p=0 "IDSC-Promotional-Video/Clips-Recording/IT1 (1).mp4"
```
Para sa lahat ng clips sa isang folder (Git Bash):
```bash
for f in IDSC-Promotional-Video/Clips-Recording/*.mp4; do printf '%s,' "$(basename "$f")"; ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:format=duration -of csv=p=0:s=x "$f" | tr '\n' ','; echo; done
```

## 2. Putulin (trim)
```bash
# Mula 00:03.5, 4 segundo ang haba (re-encode = eksakto ang cut)
ffmpeg -y -ss 3.5 -i "in.mp4" -t 4 -c:v libx264 -crf 18 -preset medium -r 30 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 "renders/work/cut01.mp4"
```

## 3. I-resize sa standard format
```bash
# A) Landscape → vertical 1080x1920 na may blur background (walang nawawala sa frame)
ffmpeg -y -i "in.mp4" -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:2[bg];[0:v]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -ar 48000 "renders/work/v01.mp4"

# B) Crop sa gitna (puno ang frame, nawawala ang gilid)
ffmpeg -y -i "in.mp4" -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 18 -c:a aac -ar 48000 "renders/work/v01.mp4"

# C) Para sa landscape 1920x1080: palitan ang 1080:1920 ng 1920:1080
```
Kung walang audio ang clip at kailangan sa concat, magdagdag ng tahimik na audio: `-f lavfi -i anullsrc=r=48000:cl=stereo -shortest` (idagdag bilang pangalawang input, at `-map 0:v -map 1:a`).

## 4. Pagdugtungin (concat)
Siguraduhing **pareho** ang resolution, fps, codec, at audio ng lahat (gawin muna ang hakbang 3).
```bash
# renders/work/list.txt:
#   file 'v01.mp4'
#   file 'v02.mp4'
ffmpeg -y -f concat -safe 0 -i "renders/work/list.txt" -c copy "renders/work/montage.mp4"
```
Kung may error o sira ang tunog, i-re-encode: palitan ang `-c copy` ng `-c:v libx264 -crf 18 -c:a aac -ar 48000`.

## 5. Audio
```bash
# Normalize (social media: -14 LUFS, true peak -1 dB)
ffmpeg -y -i "in.mp4" -c:v copy -af loudnorm=I=-14:TP=-1:LRA=11 -c:a aac -b:a 192k -ar 48000 "out.mp4"

# Palitan ang audio ng voice over (video na walang tunog + vo.mp3)
ffmpeg -y -i "video.mp4" -i "audio/edge/vo.mp3" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "out.mp4"

# Voice over + music na humihina kapag may nagsasalita (ducking), tapos normalize
ffmpeg -y -i "video.mp4" -i "vo.mp3" -i "music.mp3" -filter_complex "[2:a]volume=0.35[m];[m][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[duck][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest "out.mp4"
```
Pagdugtungin ang TTS segments (mula sa `tools/tts/tts.py script`): gumawa ng `list.txt` ng mga `NN.mp3` at `ffmpeg -f concat -safe 0 -i list.txt -c:a libmp3lame -q:a 2 vo.mp3`. Para sa pagitan (`--gap`), gamitin ang `start` sa `manifest.json` at `adelay` (hal. `[1:a]adelay=5300|5300[a1]`), o i-import sa Blender VSE.

## 6. Captions
```bash
# I-burn ang SRT (mula sa tts.py: audio/<provider>/captions.srt). Sa Windows, escape ang colon ng drive (C\:) kapag absolute path.
ffmpeg -y -i "in.mp4" -vf "subtitles=audio/edge/captions.srt:force_style='FontName=Arial,FontSize=14,Outline=2,MarginV=60'" -c:v libx264 -crf 18 -c:a copy "out.mp4"
```
Mas ligtas: patakbuhin ang ffmpeg mula sa folder ng project para relative ang path ng SRT.

## Final check
`ffprobe` ang output: tama ang resolution, 30 fps, may audio, at tamang haba. Panoorin ang simula at dulo (o kumuha ng frames: `ffmpeg -ss 2 -i out.mp4 -frames:v 1 renders/work/check.png`) bago sabihing tapos. Isulat sa `PROJECT.md`.

## 🪶 Lite mode
Isang ffmpeg command kada hakbang. Kopyahin ang eksaktong command sa itaas; palitan lang ang filenames. Pagkatapos ng bawat isa, `ffprobe` ang output.
