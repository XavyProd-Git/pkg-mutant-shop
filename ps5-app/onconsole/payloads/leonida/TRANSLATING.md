# Translating the Leonida menu

The menu ships in English only. You translate it yourself with one file: `/data/leonida/lang/language.json` on the PS5.

## How

1. Open `language.json` (next to this file): every text of the menu, each with an empty translation.
2. Fill in the empty values (the ones you leave empty stay English). The key (left) is the English text exactly as the menu shows it. Do not change the keys.

   ```json
   {
     "God mode": "Tryb boga",
     "Vehicle Menu": "Menu pojazdów"
   }
   ```

3. Save the file as UTF-8 and put it at `/data/leonida/lang/language.json` (the loader makes the `lang` folder: FTP, or
   the same way you copy `menu.log` off the console). Up to v0.5b the place was `/data/leonida/language.json`: a
   file there (yours from before, or one put there after an old guide) is moved into `lang/` by the loader, nothing
   to do by hand.
4. Start the game with the Leonida loader. The menu reads the file once at start: **Settings → Language** shows
   `texts loaded: N`. After editing the file, switch **Settings → Language file** off and on again to read it again.

## The menu's name stays

The name of the menu and its author are not translated: "Leonida" (the title), the "Leonida Menu ... loaded"
message, the link and the credit are not in `language.json`. Texts that contain a name (for example "Leonida blue",
"Leonida: menu hidden ...") can be translated, but the translation must keep the name: a translation without
"Leonida", "LeonidaVI", "AlexZero" or "goodfeelings" where the English has it is ignored (that text stays English,
and `loader.log` says how many were ignored).

## Rules

- A key you leave out, or an empty value (`""`), shows the English. You can translate a few texts and leave the rest.
- If the same key appears twice, the later one counts.
- Standard JSON: escape `"` as `\"` and `\` as `\\`; `\n` is a new line; `ą` works too. Commas between entries,
  none after the last one.
- Keep things like `%d`, `~INPUT_FRONTEND_ACCEPT~`, `~n~`, `~b~` and `&amp;` exactly as they are in the English.
- Spaces at the start or end of a text (`" (next "`) are part of it: keep them in the translation.
- `<` and `>` become `(` and `)` (the menu's text is HTML).
- A translation may be up to 120 bytes (Polish letters take 2 bytes each); a longer one is ignored and the English
  shows. Where a translation does not fit its place on screen (a row, a status line, a notification), the end is cut
  off, never in the middle of a letter: keep texts about as short as the English.
- The file may be up to 1 MB; the loaded texts up to 128 KB.
- If the file is not valid JSON nothing is loaded: `/data/leonida/logs/loader.log` says the line and column, and
  **Settings → Language** says `language.json is not valid JSON`.

## What is not translated

- Names that come from the game: vehicles, weapons, places, models, outfits, clothing, radio stations and songs,
  category names the game has its own text for. The game shows them in its own language already.
- Big generated name lists (spawnable models, places, outfits, animations by dictionary name).
- Logs (`menu.log`, `loader.log`).

## Older loaders = English

The file is read by the loader's resident helper (the game itself cannot open `/data`). An older loader shows
English; Settings → Language says why.

## Fonts

Polish (and other Latin) letters need the menu's fonts to have them. If a letter shows as a box, pick another
**Options font** in Settings → Fonts.
