---
name: tts-voiceover
description: Voice over gamit ang tools/tts/tts.py - Edge TTS na libre para sa draft (Tagalog fil-PH Blessica o Angelo), Azure AI Speech o ElevenLabs para sa final kapag may key at OK ng user (may cost guard). Kasama ang voiceover.txt format, pronunciation file para sa English terms at acronyms, manifest at captions SRT. Use when the user asks for voice over, narration, TTS, "boses", pronunciation fixes, or audio for a video.
---
<!-- GENERATED mula sa skills/tts-voiceover/SKILL.md ng tools/sync_skills.py. Huwag i-edit dito: i-edit ang skills/tts-voiceover/SKILL.md, tapos patakbuhin ang: uv run --python 3.12 tools/sync_skills.py -->

# TTS voice over

Pareho ang pattern sa TZC Video Studio: **libre sa draft, bayad lang sa final kapag may key at OK ang user.**

| Provider | Presyo | Lisensya | Kailan |
|---|---|---|---|
| `edge` (default) | Libre | ⚠️ Hindi official na API: personal, school, at pag-aaral lang | Draft, at final ng school projects |
| `azure` | Libre hanggang 0.5M chars kada buwan (F0), tapos bayad | ✅ Official (sabihing synthetic ang boses) | Final ng ad o produkto ng totoong negosyo |
| `elevenlabs` | **Bayad** (Free plan: walang commercial license) | ✅ Commercial sa paid plan | Pinaka-natural; final kapag gusto ng user |

Mga boses (Edge at Azure): `blessica` = fil-PH-BlessicaNeural (babae), `angelo` = fil-PH-AngeloNeural (lalaki), `rosa`, `james` (en-PH). Listahan: `uv run tools/tts/tts.py voices`.

## Mga hakbang
1. **Script:** isulat ang `<Project>/voiceover.txt`, isang segment kada linya (tugma sa shot list):
   ```
   # id | voice | text
   01 | blessica | Kapag may bagyo, saan ka pupunta?
   02 | angelo   | Gamit ang E-LIKAS, makikita mo agad ang pinakamalapit na *evacuation center*.
   ```
   Tagalog ang main language. Panatilihing English ang technical terms; puwedeng lagyan ng `*asterisk*` (tinatanggal ito bago basahin).
2. **Dry run (walang audio, walang bayad):** tingnan kung paano babasahin (may respelling):
   ```bash
   uv run tools/tts/tts.py script <Project>/voiceover.txt --dry-run
   ```
3. **Draft (Edge, libre):**
   ```bash
   uv run tools/tts/tts.py script <Project>/voiceover.txt
   ```
   Output: `<Project>/audio/edge/NN.mp3`, `manifest.json` (simula at haba ng bawat segment), at `captions.srt` (orihinal na text). May cache kada segment: ang binago lang ang inuulit.
4. **Pakinggan ng user.** Ayusin ang bigkas (sa ibaba) o ang `--rate -10%` kung mabilis.
5. **Final (kung gusto ng user ang mas magandang boses):**
   - Kailangan ng key sa `.env` (tingnan ang `.env.example`). **Huwag i-print ang `.env`.**
   - Patakbuhin muna nang walang `--approved-cost`: ipapakita nito ang bilang ng characters at hihinto. **Ipakita ito at ang script sa user, at hintayin ang OK.**
   ```bash
   uv run tools/tts/tts.py script <Project>/voiceover.txt --final --provider azure
   uv run tools/tts/tts.py script <Project>/voiceover.txt --final --provider azure --approved-cost   # pagkatapos ng OK
   ```
   ElevenLabs: `--provider elevenlabs --voice <VOICE_ID>` (o `ELEVENLABS_VOICE_ID` sa `.env`).
6. Idugtong sa video gamit ang **clip-edit** skill. Isulat sa `PROJECT.md` ang provider, boses, at lisensya.

Isang linya lang (pang-test ng bigkas):
```bash
uv run tools/tts/tts.py say "Ito ang E-LIKAS" --voice angelo --out <Project>/audio/test.mp3
```

## Tamang bigkas
Binabasa ng fil-PH voice ang English na parang Tagalog. Para sa `edge` at `azure`, pinapalitan ang mga salita ayon sa:
- `tools/tts/pronunciation.json`: pang-workspace (hal. `"IDSC": "ay-di-es-si"`)
- `<Project>/pronunciation.json`: pang-project (pareho ang format; mas mataas ito)

Eksakto at case-sensitive ang key. Tagalog spelling na may gitling ang value. Pakinggan gamit ang `say` bago ang buong script. Sa ElevenLabs, hindi pinapalitan ang text.

## Troubleshooting
| Problema | Solusyon |
|---|---|
| `uv run` humihingi ng Python 3.12 | `uv python install 3.12` (magtanong muna sa user; `docs/SETUP.md`) |
| Edge: walang audio o connection error | Kailangan ng internet. Subukan ulit; baka pansamantalang down |
| Azure HTTP 401 | Mali ang key o region sa `.env` |
| Azure HTTP 429 | F0 limit (20 requests kada minuto): maghintay at ulitin (may cache) |
| Mali ang bigkas ng pangalan | Idagdag sa `pronunciation.json`, `say` para pakinggan |

## 🪶 Lite mode
Isang command kada hakbang: dry-run → draft → ipapakinig sa user. Huwag patakbuhin ang `--approved-cost` nang walang malinaw na "OK" ng user sa chat.
