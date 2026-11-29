# IDSC Promotional Video

> Ginawa: 2026-11-29 mula sa `_template/`. Basahin ito (at ang `MEMORY.md`) sa simula ng bawat session. Sa dulo, i-update ang *Status log*.
> ⚠️ Public ang repo: walang totoong pangalan ng tao, estudyante, o may-ari ng laptop dito, at walang path na may username.
> ⚠️ **May mukha ng mga tao ang raw clips.** Huwag i-commit ang anumang clip, frame, o screenshot mula rito. Huwag isulat ang pangalan ng mga tao sa clips (kahit nasa filename).

## 1. Brief
| | |
|---|---|
| **Layunin** | Promotional video ng paaralan (IDSC) na nagpapakita ng mga program. *(kumpirmahin sa user)* |
| **Audience** | (hal. incoming college at SHS students at mga magulang) *(kumpirmahin)* |
| **Haba** | (TODO) |
| **Format** | Malamang 1080x1920 vertical (may TikTok references). *(kumpirmahin)*. 30 fps, MP4 |
| **Platform** | TikTok / Facebook? *(kumpirmahin)* |
| **Wika** | (TODO) |
| **Boses** | (TODO: Edge TTS draft, o music lang?) |
| **Style** | Tingnan ang `tiktok-reference-video/` (8 clips). Blender para sa intro, outro, titles, at logo animation? *(kumpirmahin)* |
| **Music** | CC0 o orihinal lang (TODO) |
| **Deadline** | (TODO) |

## 2. Source footage (read-only, hindi naka-commit)
`Clips-Recording/`: 163 na .mp4. Nakagrupo ayon sa program sa filename:

| Grupo | Bilang (tantiya) |
|---|---|
| BA | 6 |
| BSHM / HM | ~35 |
| Crim | 15 |
| Educ | 3 |
| IT | 30 |
| SHS | 8 |
| TM | 15 |
| Iba pa (scenes, VID_*, ibang shots) | ~50 |

`tiktok-reference-video/`: 8 na .mp4 bilang style reference (hindi gagamitin sa final, hindi kokopyahin ang music o graphics).

Kailangan pa: ffprobe ng resolution, fps, at haba ng bawat clip (kapag may ffmpeg na; tingnan ang **clip-edit** skill).

## 3. Shot list
| # | Haba | Visual | Camera | Voice over / text | Source | Status |
|---|---|---|---|---|---|---|
| 1 | | Intro / logo (Blender) | | | Blender | todo |
| 2 | | Program montage | | | Clips-Recording | todo |
| 3 | | Outro / call to action | | | Blender | todo |

## 4. Assets at credits
| Asset | Saan ginamit | Pinagmulan | Lisensya | Credit |
|---|---|---|---|---|
| Raw clips | Montage | Kuha ng team (Clips-Recording) | May pahintulot ng paaralan? *(kumpirmahin)* | (walang pangalan ng tao sa public repo) |
| IDSC logo | | (TODO: official file mula sa paaralan) | Pag-aari ng paaralan; may pahintulot? | |

## 5. Status log
### 2026-11-29
- **Nagawa:** Ginawa ang PROJECT.md. Hindi ginalaw ang `Clips-Recording/` at `tiktok-reference-video/`.
- **Desisyon:** Hindi naka-commit ang raw clips at references (`.gitignore`).
- **Susunod:** Kumpirmahin ang brief sa user. I-install ang ffmpeg (kailangan ng OK), at i-ffprobe ang clips. Panoorin ang references at isulat ang style notes dito.
