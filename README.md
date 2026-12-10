# FabStyle English

A fan English translation patch for **FabStyle**, the Japan-only Nintendo 3DS fashion-shop game
(title ID `0004000000071D00`). Works on Citra / Azahar and on real 3DS consoles with Luma3DS.

**[Download the latest release](../../releases/latest)** · Project page: https://no-check9467.github.io/FabStyle-English/

> **Playing on a real 3DS? Download the fixed v0.9.5 beta build here:**
> Official `v0.9.5-beta` freezes real 3DS consoles at the end of 13 cutscenes (#5, #6, #7) because those videos lost one frame during re-encoding, breaking the 3D left/right frame pairing.
>
> **[Download the ready-to-play 3DS-fixed release (`v0.9.5-beta-3ds-fix`)](https://github.com/celiarazika/FabStyle-English/releases/tag/v0.9.5-beta-3ds-fix)** — all 20 cutscenes play to the end on real 3DS hardware with English subtitles intact (no PC script or dump needed). Delete any previous `SD:/luma/titles/0004000000071D00/` folder before installing.
> *(Community fix based on No-Check9467's v0.9.5 beta translation and subtitles, redistributed with permission. Requires your own clean Japanese v1.0 copy of the game.)*

<img src="images/dialogue.png" width="280" alt="Story dialogue"> <img src="images/glossary.png" width="280" alt="Phone glossary, A-Z"> <img src="images/romance.png" width="280" alt="Profiles and relationships">

## Translated
- All story dialogue, menus and messages
- Items, characters, shops, brands, salon options and mails
- Phone glossary (A–Z tabs, alphabetical order) and character list (A–Z)
- Interface text built into the game program (money screens, filters, stock buying)
- Buttons, titles and labels drawn in images
- Cutscene videos: English subtitles (voices stay Japanese), opening logo, narration boxes and ending credits (people's names kept in Japanese)
- Voiced real-time 3D scenes: the English transcript is shown on the bottom screen (voices stay Japanese)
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
so you get `.../mods/0004000000071D00/romfs`. Keep the folder name exact, then fully close and restart Manic EMU.

**Real 3DS (Luma3DS):** install your FabStyle `.cia` as usual, then copy the `luma` folder from the zip's
`3DS-SD-card-root` folder to the **root** of the SD card. The result must be `SD:/luma/titles/0004000000071D00/`,
**not** `SD:/3ds/luma/...`. Hold SELECT at power-on and enable **Enable game patching**.

Use a clean, unpatched Japanese copy (v1.0) and don't combine this patch with another translation.

To uninstall, delete the `0004000000071D00` folder.

## Known issue: cutscenes freeze a real 3DS in v0.9.5 (#5, #6, #7)

On a real console the top screen goes black and the game hangs at the end of 13 of the 20 cutscenes.
Emulators are not affected.

Thirteen movies lost one video frame when they were re-encoded, leaving an odd stored-frame count.
The movies are 3D interleaved (`layout 0`, left eye first), so stored frames must come in left/right
pairs; an odd count leaves the final pair incomplete and the hardware player hangs.

- **Ready-to-play fix (no tools needed):** download [`v0.9.5-beta-3ds-fix`](https://github.com/celiarazika/FabStyle-English/releases/tag/v0.9.5-beta-3ds-fix)
  (delete any existing `SD:/luma/titles/0004000000071D00/` folder first, then install as usual).
- **Quick workaround (no English cutscene subtitles):** delete `SD:/luma/titles/0004000000071D00/romfs/Movie/*.moflex`
  (keep `Movie.g1t`). LayeredFS falls back to the game's original Japanese videos; the rest of the translation stays in English.
- **Rebuild script:** [`tools/fix-cutscene-freeze.ps1`](tools/fix-cutscene-freeze.ps1) rebuilds the 13 affected movies against the untouched
  Japanese originals, restoring the exact frame count and PCM audio while keeping the burned-in English subtitles. Verified on a real 3DS with Luma3DS.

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
