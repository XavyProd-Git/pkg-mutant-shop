# Saved locations: one XML file per location

**Teleport Menu -> Saved locations** lists every `.xml` file in the folder `/data/leonida/xml/teleports/`. Each
file is one location: its name, who made it (the author) and where it is. The loader creates the folder.

**Share a location:** copy its file from that folder to a friend; they copy it into their own
`/data/leonida/xml/teleports/` by FTP and press **Reload folder** (or open the page again). The `teleports` folder in
this zip has three example files: copy them there the same way.

## File name

The menu names a new file `<name>_by_<author>.xml`, for example `Vice Beach_by_AlexZero.xml`. In the file name only
letters A-Z / a-z, digits, spaces, `-` and `_` are kept; any other character (also `&`, `.`, `/`, accented letters,
emoji) becomes `_`, and each part is at most 40 characters. If that name is taken already, the new file gets ` (2)`,
` (3)` ... : nothing is ever overwritten. The file name is only a label: the menu shows the `name` and `author` from
inside the file, so you may rename files freely (keep the `.xml` ending; names starting with `.` are ignored).

## Format

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- Leonida saved location (XML_TELEPORTS.md). Share it: copy this file into /data/leonida/xml/teleports/ -->
<Teleports version="2">
  <Location name="Sixth &amp; Harper" author="Leonida" x="1564.53" y="216.90" z="4.10" heading="180.0"/>
</Teleports>
```

| Attribute | |
|---|---|
| `name` | Shown in the menu (UTF-8, up to 31 bytes; longer names are cut). Missing = "Location N". Write `&` as `&amp;`, `<` as `&lt;`, `"` as `&quot;`. Bytes that are not valid UTF-8 show as `?`. |
| `author` | Who made it, shown after the name ("by Leonida"). Same rules as `name`. Missing = nothing shown. |
| `x`, `y`, `z` | Required. Where the player stands; `z` is about 1 m over the floor (what the menu saves). Indoors works: the teleport finds the floor and waits for the interior, like Places. `x` and `y` must be within -12000..12000 and `z` within -200..3000 (the map), else the location is skipped. |
| `heading` | Optional: the direction you face, in degrees (0 = north, 90 = west). Missing = keep the current one. |
| `version` (on `<Teleports>`) | The format: `2` = this one. Not required. |

Other attributes and comments are ignored. A file may hold more than one `<Location>` (all are listed; deleting one
in the menu removes only that line, the file goes when nothing is left in it). A file the menu cannot read (over
64 KB, no valid `<Location>`, or a `<Location>` with a missing / non-number / off-map coordinate) is skipped and
counted; `loader.log` names the first such file and why. The menu lists up to 200 locations, sorted by name; with
more, a "More locations not shown" row says how many are left out.

## Menu rows (Teleport Menu -> Saved locations)

| Row | What it does |
|---|---|
| Save current position | Asks on the PS5 keyboard for the location's name, then for the author (your name: the keyboard starts with the last author you typed), then writes the new file where you stand, facing the way you face. Cancel on either keyboard = nothing is saved. It also fills "Teleport to saved position". The Teleport Menu's own "Save current position" fills only that single slot, no file. |
| Cross on a location | Teleport (default) or Delete: what Cross does on a location row. Back to Teleport each time the page opens. |
| Reload folder | Lists the folder again (after an FTP copy or edit); it is also listed every time the page opens. Its value shows what happened last: `locations: 8`, `locations (bad files: loader.log): 8`, `loader update needed` (the loader running is older than the menu), or `file error N` (`loader.log` says why: 3 = that location is no longer in the folder: press Reload folder; 33 = position outside the map; 17 = 99 files with that name already). |
| (the locations) | "Name  by Author". Cross: teleport there, in your vehicle if you are in one (or Delete, see above: the file is removed). |

## From the old single file (v0.5 test builds)

If `/data/leonida/xml/teleports.xml` (the old one-file list) is there, the loader moves each of its locations into
its own file in `teleports/` (author "unknown") the first time the page is opened, and renames the old file to
`teleports.xml.migrated` (kept, never deleted). Lines it could not read stay only in the `.migrated` file.

The last author you typed is kept in `/data/leonida/config/teleport_author.txt`.
