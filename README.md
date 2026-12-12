# FabStyle English

A fan English translation patch for **FabStyle**, the Japan-only Nintendo 3DS fashion-shop game
(title ID `0004000000071D00`). Works on Citra / Azahar and on real 3DS consoles with Luma3DS.

> **Community Fix v2 (`v0.9.5-beta-3ds-fix-v2`) — [Download from Releases](https://github.com/celiarazika/FabStyle-English/releases/tag/v0.9.5-beta-3ds-fix-v2)** *(delete any older `0004000000071D00` patch folder before installing)*
>
> - **Real-time audio-synced top-screen subtitles** for all 10 voiced 3D engine scenes (`Sub01`–`Sub10`, 78 timed cues — replaces the static bottom-screen transcript wall that spoiled the whole scene, restores 4 missing lines in Leo's beach monologue, and brings back the pink *"Now Playing"* card + *Skip* button on the bottom screen).
> - **Luma3DS UI text & style tag fix:** relocates 178 program strings out of `.text` slack (`0x002841fc+`) so Luma3DS's LayeredFS patch no longer corrupts labels on real 3DS hardware (`Season`, `Pink`, `Fur`, `Exam Topics`, `[Gal-Style]` showing as `[S]`, etc.).
> - **Real 3DS cutscene freeze fix:** rebuilds the 13 `.moflex` movies that lost 1 frame in official `v0.9.5-beta` (#5, #6, #7), so all 20 video cutscenes play smoothly to the end on real 3DS consoles.
> - **Emulator-only crash notice (Azahar / Manic EMU):** crashing on real-time 3D scenes (Leo's beach, George's mansion/office/hotel, Ricky's fight)? That is an **Azahar emulator core bug** (happens even on an unpatched Japanese ROM). Use **Citra** on PC/Mac/Android, or switch **Manic EMU**'s 3DS core from **Azahar** to **Citra** in the game settings!
>
> *(Unofficial community build based on No-Check9467's v0.9.5 beta translation and subtitles, redistributed with permission. Requires your own clean Japanese v1.0 copy of the game.)*

## Translated
- All story dialogue, menus and messages
- Items, characters, shops, brands, salon options and mails
- Phone glossary (A–Z tabs, alphabetical order) and character list (A–Z)
- Interface text built into the game program (money screens, filters, stock buying)
- Buttons, titles and labels drawn in images
- Cutscene videos: English subtitles (voices stay Japanese), opening logo, narration boxes and ending credits (people's names kept in Japanese)
- Voiced real-time 3D scenes: real-time audio-synced English subtitles on the top screen (voices stay Japanese), with the *"Now Playing"* card and *Skip* button on the bottom screen
- Dates: month names (Apr, May…) instead of "3 yr 4 mo" on the date window, start-of-month banner and money screens

## Not translated (yet)
- Save slots still show the date as "yr / mo" numbers
- Ending song lyrics
- A few labels inside Academy lesson diagrams
- The name-entry keyboard (English letters are under その他)

Money stays in yen. Character names use the game's own English spellings (Leo, Yves, Alisa, Suezou…).

## Install
Pick one zip from the release: **`-Emulator-Citra-Azahar-ManicEMU.zip`** for Citra / Azahar (PC, Android) and Manic EMU (iOS),
or **`-3DS-Luma.zip`** for a real 3DS. Both contain the same translation.

You need your own copy of the game; the patch does not contain it.

**Citra / Azahar (PC):** copy `Citra/0004000000071D00` from the zip into the emulator's `load/mods/` folder
(right-click the game > Open Mods Location), so you get `load/mods/0004000000071D00/romfs` and `.../exefs/code.ips`.

**Citra / Azahar (Android):** copy `Citra/0004000000071D00` into `<emulator user folder>/load/mods/`
(create `load` and `mods` if needed), then fully close and restart the emulator.

**Manic EMU (iPhone / iPad, no computer needed):** unzip the download in the Files app, copy the folder
`Citra/0004000000071D00` and paste it into `On My iPhone/Manic EMU/3DS/load/mods/` (create `load` and `mods` if needed),
so you get `.../mods/0004000000071D00/romfs`. Keep the folder name exact, **switch the game's 3DS core from Azahar to Citra in Manic EMU's settings** (see emulator note below), then fully close and restart Manic EMU.

**Real 3DS (Luma3DS):** install your FabStyle `.cia` as usual, then copy the `luma` folder from the zip's
`3DS-SD-card-root` folder to the **root** of the SD card. The result must be `SD:/luma/titles/0004000000071D00/`,
**not** `SD:/3ds/luma/...`. Hold SELECT at power-on and enable **Enable game patching**.

Use a clean, unpatched Japanese copy (v1.0) and don't combine this patch with another translation.

To uninstall, delete the `0004000000071D00` folder.

## Known emulator-only issue: real-time 3D scenes crash on Azahar / Manic EMU default core

If the game crashes during **real-time 3D engine scenes** — such as **Leo's beach scene**, **George's mansion / office / hotel scenes**, or **Ricky's fight scene** — on **Azahar** (PC / Mac / Android) or **Manic EMU** (iOS):

- **This is an Azahar emulator core bug, not a patch bug.** It occurs at the exact same spots even on an **unpatched Japanese copy** of FabStyle (#26, #37). Real 3DS hardware and **Citra** are unaffected.
- **Fix on PC / Mac / Android:** play on **Citra** (e.g. PabloMK7 Citra / Lime3DS) instead of Azahar, or load your save in Citra to pass those scenes.
- **Fix on Manic EMU (iPhone / iPad):** open FabStyle's game settings in Manic EMU, change the 3DS emulation core from **Azahar** to **Citra**, and fully restart Manic EMU.

## What's fixed in Community Fix v2 (`v0.9.5-beta-3ds-fix-v2`)

1. **Real-time top-screen subtitles for voiced 3D scenes (`tools/build_event3d_subs.py`, `tools/build_code_ips.py`):**
   Replaces `v0.9.5-beta`'s static bottom-screen transcript wall of text with an ARM32 subtitle hook synchronized to the 60 Hz scene timer (`Sub01`–`Sub10`, 78 cues), restores 4 missing lines (~26 s) of Leo's Sweetbriar monologue in `Sub01` + crowd reactions in `Sub02`, and restores the bottom-screen *"Now Playing"* card and *Skip* button.
2. **Luma3DS UI text & style tag corruption fix (`tools/build_code_ips.py`):**
   In `v0.9.5-beta`, 178 translated strings were placed at `0x00284200..0x00284bff` right where Luma3DS writes its `romfsRedirPatch` stub (`0x002841fc`), corrupting labels like `Season`, `Pink`, `Fur`, `Exam Topics`, and `[Gal-Style]` (`[S]`) on real 3DS consoles. All 178 strings are relocated cleanly into `.rodata` slack (`0x002b9400+`).
3. **Real 3DS video cutscene freeze fix (`tools/fix-cutscene-freeze.ps1`):**
   Thirteen `.moflex` movies lost one video frame when re-encoded in `v0.9.5-beta`, leaving an odd stored-frame count in stereoscopic 3D-interleaved (`layout 0`) video and hanging the hardware player at the end of playback (#5, #6, #7). All 13 affected videos are rebuilt to exact even frame parity with uncompressed 32 kHz stereo PCM audio in [`v0.9.5-beta-3ds-fix-v2`](https://github.com/celiarazika/FabStyle-English/releases/tag/v0.9.5-beta-3ds-fix-v2).

## What's new in v0.9.5 beta
- Cutscene videos now have English subtitles, plus translated opening logo, narration boxes and ending credits
- Voiced real-time 3D scenes (no text box in the original) show an English transcript on the bottom screen
- Month names instead of "yr / mo" counters on the date window, start-of-month banner and money screens
- Two smaller downloads: one zip for emulators (Citra, Azahar, Manic EMU), one for a real 3DS
- Install steps for Manic EMU on iPhone / iPad

## v0.9.3 beta
- Fixed academy quiz questions cut off at the bottom of the box (20 questions shortened to 3 lines)
- Quiz questions that rely on Japanese cultural knowledge (chopstick manners, kaiseki dishes, keigo,
  business terms...) now give an English hint, like the literal meaning of the Japanese word

## v0.9.2 beta
- Fixed cut-off text: the game doesn't scroll, so lines past the box were lost. About 300 dialogue, quiz and
  study texts were re-wrapped or shortened to fit
- Fixed spaces showing as "_" in the dialogue box
- Fixed truncated labels on the character card (promotions) and the monthly goal banner

## v0.9.1 beta
- Rebuilt entirely on the original Japanese game files: title menu, logo and several screens that stayed
  in Japanese on a clean copy are now translated (216 files + code.ips)
- More image text translated: title menu, buttons, seasons, brand logos, avatar/dresser/closet screens, save screens
- Install fix: the 3DS folder is now called `3DS-SD-card-root` (it was easy to copy it into `SD:/3ds` by mistake)
- Install steps for Android emulators and a troubleshooting section in README.txt

## Reporting problems
Open an issue with a screenshot and where it happened (Japanese text left, cut-off lines, typos).

## Credits
Solo fan project, made with PowerShell, Citra, Git CMD and Python.

Everything is translated from the original Japanese game files; no text or images from earlier fan
translations are used.

FabStyle is © Koei Tecmo Games. Unofficial fan project, not affiliated with or endorsed by them.
