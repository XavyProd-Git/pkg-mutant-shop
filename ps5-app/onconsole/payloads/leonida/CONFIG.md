# config.json: saved settings

`/data/leonida/config.json` keeps a fixed list of safe menu rows. You can edit it by hand (the menu and the loader
must not be writing it at that moment: edit it while the game is closed).

```json
{
  "godMode": true,
  "infiniteAmmo": true,
  "loadOnStart": false,
  "neverWanted": true,
  "speedometer": true
}
```

## Settings rows (Settings menu)

| Row | What it does |
|---|---|
| Load on start | Off by default. On: the file is applied ~10 s after the menu starts. Stored in the file as `"loadOnStart"`. |
| Save settings | Writes every listed row's current value now. |
| Load saved settings | Applies the file now. |
| Delete saved settings | Writes `{}` (and Load on start goes off). |
| Saved settings | What happened last (saved, loaded, an error). |

Nothing is saved or applied by itself: a saved option that crashed the game would crash every start.

**Crash guard**: before the menu applies the file at start, the loader writes `/data/leonida/config.applying` and
deletes it once the game has run 60 s after that. If a start finds it still there (the game closed right after the
last load), the file is not applied, `loadOnStart` is set to `false`, the loader logs it and shows "Saved settings
not loaded: the game closed last time right after loading them". Closing the game yourself within those 60 s counts
the same way.

## Keys

Toggles are `true` / `false`; numbers are clamped to the row's range. A key missing = the menu's default.

| Key | Row |
|---|---|
| `godMode` | Self Menu: God mode |
| `infiniteHealth` | Self Menu: Infinite health (ragdoll) |
| `noRagdoll` | Self Menu: No ragdoll |
| `infiniteBreath` | Self Menu: Infinite breath |
| `infiniteStamina` | Self Menu: Infinite stamina |
| `infiniteFocus` | Self Menu: Infinite focus |
| `neverWanted` | Wanted Level Menu: Never wanted |
| `policeIgnoreMe` | Wanted Level Menu: Police ignore me |
| `crimesAddNoStars` | Wanted Level Menu: Crimes add no stars |
| `vehicleGodMode` | Vehicle Menu: God mode |
| `noVisualDamage` | Vehicle Menu: No visual damage |
| `bulletproofTyres` | Vehicle Menu: Bulletproof tyres |
| `infiniteFuel` | Vehicle Menu: Infinite fuel |
| `autoFlip` | Vehicle Menu: Auto flip |
| `speedometer` | Vehicle Menu: Speedometer |
| `spawnInside` | Vehicle Menu → Spawn Options: Spawn inside |
| `deletePreviousSpawn` | Spawn Options: Delete previous spawn |
| `randomStyle` | Spawn Options: Random style |
| `spawnCustomized` | Spawn Options: Spawn customized |
| `infiniteAmmo` | Weapon Menu: Infinite ammo |
| `noReload` | Weapon Menu: No reload |
| `noVignette` | Misc Menu → Screen Effects: No vignette |
| `noDepthOfField` | Screen Effects: No depth of field |
| `noDarkEdges` | Screen Effects: No dark edges |
| `noLensFlare` | Screen Effects: No lens flare |
| `loadOnStart` | Settings: Load on start |

A key the menu does not know (a newer menu's, a typo) stays in the file and is ignored (menu.log counts them).
Saving keeps every key it does not write, sorted by name, 2-space indent; the write goes to a temp file and is then
renamed, so a crash never leaves half a file. If the file is not valid JSON, the loader neither applies nor
overwrites it: `loader.log` says the line and column.

Not listed on purpose: anything that spawns or loops on peds / props, moves the player or the camera, holds a ped /
vehicle handle or changes the world, model / outfit swaps, co-op / online, 60 FPS.

An older loader or safe mode: nothing is read or written.
