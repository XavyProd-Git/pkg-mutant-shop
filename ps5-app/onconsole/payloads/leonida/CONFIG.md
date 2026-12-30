# config.json: saved settings

`/data/leonida/config/config.json` keeps every normal setting of the menu: each toggle, slider and list that holds a lasting
choice (god modes, multipliers, speeds, visual toggles, vehicle, weapon, world, camera / FOV, radio, speedometer...).
You can edit it by hand (the menu and the loader must not be writing it at that moment: edit it while the game is
closed).

Up to v0.5b the file was `/data/leonida/config.json`. The loader moves it into `config/` by itself at its next
start (also one you put at the old place later); nothing is deleted, a second file of the same name is kept next
to it as `config.json.old`.

```json
{
  "godMode": true,
  "healthBodyLockSweat": true,
  "infiniteAmmo": true,
  "loadOnStart": true,
  "timeFreezeTime": true,
  "vehicleInfiniteNitro": true,
  "vehicleNitro": true,
  "viewCameraFOV": 60
}
```

## Settings rows (Settings menu)

| Row | What it does |
|---|---|
| Load on start | Off by default. On: the file is applied ~10 s after the menu starts. Stored in the file as `"loadOnStart"`. |
| Save settings | Writes every setting row's current value now (~190 keys). |
| Load saved settings | Applies the file now. |
| Delete saved settings | Writes `{}` (and Load on start goes off). |
| Saved settings | What happened last (saved, loaded, an error). |

Nothing is saved or applied by itself: a saved option that crashed the game would crash every start. Loading sets each
row exactly as pressing it would (rows the file does not name keep their value), and does it twice a quarter second
apart so a row that switches another one on (moving Sweat (%) turns Lock sweat on) ends as saved.

**Crash guard**: before the menu applies the file at start, the loader writes `/data/leonida/config/config.applying` and
deletes it once the game has run 60 s after that. If a start finds it still there (the game closed right after the
last load), the file is not applied, `loadOnStart` is set to `false`, the loader logs it and shows "Saved settings
not loaded: the game closed last time right after loading them". Closing the game yourself within those 60 s counts
the same way.

## Keys

Toggles are `true` / `false`; numbers are clamped to the row's range; a list is its option number (0 = the first).
A key missing = the row keeps its value. The 25 keys of the first version keep their names (`godMode`,
`vehicleGodMode`, `speedometer`, `noVignette`...). Every other key is made from the English menu text: the row that
opens the page + the row itself, in camelCase, letters and digits only, text in brackets and the word "Menu" left
out ("Vehicle Menu" + "Infinite nitro" = `vehicleInfiniteNitro`; "View & Camera" + "FOV (50 = game)" =
`viewCameraFOV`; Radio Menu rows start with `radio`). A row renamed in a later menu gets a new key (the old one stays
in the file, unused).

| Key | Row |
|---|---|
| `loadOnStart` | Settings: Load on start |
| `teleportAutoTeleportToWaypoint` | Teleport Menu: Auto teleport to waypoint |
| `worldBlackout` | World Menu: Blackout |
| `weatherHoldThePickedWeather` | Weather Menu: Hold the picked weather |
| `weatherWavesWind` | Weather Menu: Waves & wind |
| `weatherClouds` | Weather Menu: Clouds |
| `timeSyncWithConsoleClock` | Time Menu: Sync with console clock |
| `timeFreezeTime` | Time Menu: Freeze time |
| `miscTimeWhileMenuIsOpen` | Misc Menu: Time while menu is open |
| `waterWaterLevel` | Water Menu: Water level (m) |
| `waterWaterLook` | Water Menu: Water look |
| `waterWaveHeight` | Water Menu: Wave height |
| `vehicleGodMode` | Vehicle Menu: God mode |
| `noVisualDamage` | Vehicle Menu: No visual damage |
| `vehicleNoContact` | Vehicle Menu: No contact (pass through cars) |
| `bulletproofTyres` | Vehicle Menu: Bulletproof tyres |
| `infiniteFuel` | Vehicle Menu: Infinite fuel |
| `autoFlip` | Vehicle Menu: Auto flip |
| `vehicleRemoveTracker` | Vehicle Menu: Remove tracker (no police) |
| `vehicleLockDoors` | Vehicle Menu: Lock doors |
| `vehicleNitro` | Vehicle Menu: Nitro (fire with L3) |
| `vehicleInfiniteNitro` | Vehicle Menu: Infinite nitro |
| `vehicleJump` | Vehicle Menu: Jump (L3) |
| `vehicleFlyingCar` | Vehicle Menu: Flying car (R1 up, R1 twice glides down) |
| `vehicleFlyingTopSpeed` | Vehicle Menu: Flying top speed |
| `vehicleNoSpeedCap` | Vehicle Menu: No speed cap (over 335 mph) |
| `vehicleR2BoostTo` | Vehicle Menu: R2 boost to (km/h, 0 = off) |
| `vehicleStickToGround` | Vehicle Menu: Stick to ground |
| `vehicleDriveInAir` | Vehicle Menu: Drive in air |
| `vehicleDriveOnWater` | Vehicle Menu: Drive on water |
| `speedometer` | Vehicle Menu: Speedometer |
| `vehicleMaxPerformance` | Vehicle Menu: Max performance |
| `vehicleAllParts` | Vehicle Menu: All parts (modded) |
| `vehicleNeonUnderglow` | Vehicle Menu: Neon underglow |
| `vehicleLights` | Vehicle Menu: Lights |
| `vehicleDoor` | Vehicle Menu: Door (0 = all) |
| `paintRainbowPaint` | Paint: Rainbow paint |
| `paintRainbowSpeed` | Paint: Rainbow speed |
| `infiniteAmmo` | Weapon Menu: Infinite ammo |
| `noReload` | Weapon Menu: No reload |
| `godMode` | Self Menu: God mode |
| `selfFirstPerson` | Self Menu: First person (on foot) |
| `neverWanted` | Wanted Level Menu: Never wanted |
| `wantedLevelFreezeWantedLevel` | Wanted Level Menu: Freeze wanted level |
| `wantedLevelMaxWantedLevel` | Wanted Level Menu: Max wanted level |
| `policeIgnoreMe` | Wanted Level Menu: Police ignore me |
| `crimesAddNoStars` | Wanted Level Menu: Crimes add no stars |
| `wantedLevelPoliceDifficulty` | Wanted Level Menu: Police difficulty |
| `animationsPlayOn` | Animations Menu: Play on |
| `animationsRadius` | Animations Menu: Radius (m) |
| `animationsLoop` | Animations Menu: Loop |
| `animationsBlend` | Animations Menu: Blend (smooth loop) |
| `animationsSyncWithPartner` | Animations Menu: Sync with partner (?) |
| `bodyguardInvincible` | Bodyguard Menu: Invincible |
| `bodyguardFollowMe` | Bodyguard Menu: Follow me |
| `bodyguardAttackMyTarget` | Bodyguard Menu: Attack my target |
| `bodyguardCount` | Bodyguard Menu: Count |
| `bodyguardWeapon` | Bodyguard Menu: Weapon |
| `bodyguardFormation` | Bodyguard Menu: Formation |
| `bodyguardSpacing` | Bodyguard Menu: Spacing (m) |
| `abilitiesFastSwim` | Abilities: Fast swim |
| `abilitiesSeatbelt` | Abilities: Seatbelt |
| `abilitiesBurnMode` | Abilities: Burn mode (fire-proof) |
| `abilitiesGhostRider` | Abilities: Ghost rider |
| `abilitiesHulkGodJumpPunch` | Abilities: Hulk: god, jump, punch |
| `extrasKeepEngineOn` | Extras: Keep engine on |
| `extrasDriftMode` | Extras: Drift mode (low tyre grip) |
| `extrasInstantStop` | Extras: Instant stop (L2+X) |
| `extrasCarWeapons` | Extras: Car weapons (hold R3) |
| `extrasHydraulics` | Extras: Hydraulics (L1 + stick) |
| `extrasSpeedLimiter` | Extras: Speed limiter (my car) |
| `extrasR1Stunt` | Extras: R1 stunt (hold R1) |
| `extrasIndicators` | Extras: Indicators |
| `extrasSiren` | Extras: Siren |
| `extrasMuteSiren` | Extras: Mute siren |
| `extrasSeeThrough` | Extras: See-through |
| `gunModesAndAimAirstrikeGun` | Gun modes and aim: Airstrike gun (shoot > 10 m) |
| `gunModesAndAimTenfoldBullets` | Gun modes and aim: Tenfold bullets |
| `gunModesAndAimGuidedRocket` | Gun modes and aim: Guided rocket |
| `gunModesAndAimGunMode` | Gun modes and aim: Gun mode |
| `gunModesAndAimObjectsProp` | Gun modes and aim: Objects: prop # (0 random) |
| `gunModesAndAimSlowMoAim` | Gun modes and aim: Slow-mo aim |
| `gunModesAndAimNightVisionOnAim` | Gun modes and aim: Night vision on aim (L2) |
| `gunModesAndAimInvisibleWeapon` | Gun modes and aim: Invisible weapon |
| `gunModesAndAimTriggerbot` | Gun modes and aim: Triggerbot (aim) |
| `gunModesAndAimAimSnap` | Gun modes and aim: Aim snap |
| `gunModesAndAimLaserSight` | Gun modes and aim: Laser sight (L2) |
| `gunModesAndAimLaserColour` | Gun modes and aim: Laser colour |
| `gunModesAndAimImpactFX` | Gun modes and aim: Impact FX |
| `gunModesAndAimFlamethrower` | Gun modes and aim: Flamethrower (R2) |
| `gunModesAndAimFireworkMuzzle` | Gun modes and aim: Firework muzzle |
| `faceScenariosVoiceFaceDict` | Face, scenarios, voice: Face dict |
| `faceScenariosVoiceFaceClip` | Face, scenarios, voice: Face clip # |
| `faceScenariosVoicePainSoundType` | Face, scenarios, voice: Pain sound type |
| `clearAreaRadius` | Clear area: Radius (m) |
| `clearAreaVehicles` | Clear area: Vehicles |
| `clearAreaPeds` | Clear area: Peds |
| `clearAreaAnimals` | Clear area: Animals |
| `clearAreaObjects` | Clear area: Objects |
| `trafficTrafficDensity` | Traffic: Traffic density (%) |
| `trafficFreezeTraffic` | Traffic: Freeze traffic |
| `trafficGhostTraffic` | Traffic: Ghost traffic (hidden cars) |
| `teleportToVehiclesNearestType` | Teleport to vehicles: Nearest: type |
| `teleportToVehiclesNearestNotCloserThan` | Teleport to vehicles: Nearest: not closer than (m) |
| `movementHeightForwardDistance` | Movement & height: Forward distance (m) |
| `movementHeightTeleportUpAltitude` | Movement & height: Teleport up altitude (m) |
| `spawnInside` | Spawn Options Menu: Spawn inside |
| `deletePreviousSpawn` | Spawn Options Menu: Delete previous spawn |
| `randomStyle` | Spawn Options Menu: Random style |
| `spawnCustomized` | Spawn Options Menu: Spawn customized |
| `settingsFreezeSpawnedObjects` | Settings: Freeze spawned objects |
| `settingsShowSpawnedOnMap` | Settings: Show spawned on map |
| `viewCameraFOV` | View & Camera: FOV (50 = game) |
| `viewCameraDrivingCamera` | View & Camera: Driving camera |
| `viewCameraFirstPersonInVehicles` | View & Camera: First person in vehicles (?) |
| `noVignette` | Screen Effects: No vignette |
| `noDepthOfField` | Screen Effects: No depth of field |
| `noDarkEdges` | Screen Effects: No dark edges |
| `noLensFlare` | Screen Effects: No lens flare |
| `screenEffectsNightVision` | Screen Effects: Night vision |
| `screenEffectsNightVisionGoggles` | Screen Effects: Night vision goggles |
| `consumablesAmount` | Consumables Menu: Amount |
| `consumablesSpawnTo` | Consumables Menu: Spawn to |
| `consumablesHand` | Consumables Menu: Hand |
| `bodyLookSoundFlashInvisibility` | Body, look, sound: Flash invisibility |
| `bodyLookSoundStance` | Body, look, sound: Stance |
| `bodyLookSoundThinBody` | Body, look, sound: Thin body (squeeze through gaps) |
| `bodyLookSoundMutePainSounds` | Body, look, sound: Mute pain sounds |
| `bodyLookSoundNoise` | Body, look, sound: Noise (?) |
| `bodyLookSoundKeepModelAfterDeath` | Body, look, sound: Keep model after death |
| `infiniteHealth` | Health & body: Infinite health (ragdoll) |
| `noRagdoll` | Health & body: No ragdoll |
| `infiniteBreath` | Health & body: Infinite breath |
| `healthBodyHealth` | Health & body: Health (%) |
| `infiniteStamina` | Health & body: Infinite stamina |
| `infiniteFocus` | Health & body: Infinite focus |
| `healthBodyLockSweat` | Health & body: Lock sweat |
| `healthBodySweat` | Health & body: Sweat (%) |
| `healthBodyWetClothesUpTo` | Health & body: Wet clothes up to (% of body) |
| `healthBodyAutoClean` | Health & body: Auto-clean |
| `movementSuperJump` | Movement: Super jump |
| `movementJumpHeight` | Movement: Jump height |
| `movementSuperRun` | Movement: Super run |
| `movementRunSpeed` | Movement: Run speed |
| `movementNoClipSpeed` | Movement: No clip speed |
| `stealthInvisibilityEveryoneIgnoresYou` | Stealth & invisibility: Everyone ignores you |
| `stealthInvisibilityUndetectable` | Stealth & invisibility: Undetectable (NPCs and police can't see you) |
| `stealthInvisibilityInvisible` | Stealth & invisibility: Invisible |
| `stealthInvisibilityInvisibleAlpha` | Stealth & invisibility: Invisible alpha (%) |
| `possessCloneForcefieldForcefield` | Possess, clone, forcefield: Forcefield |
| `possessCloneForcefieldPossessRadius` | Possess, clone, forcefield: Possess radius (m) |
| `possessCloneForcefieldHoldSquareToPossess` | Possess, clone, forcefield: Hold Square to possess |
| `inventoryInfiniteParachutes` | Inventory: Infinite parachutes |
| `aimbotAimbot` | Aimbot: Aimbot (hold L2) |
| `aimbotSilentAim` | Aimbot: Silent aim |
| `aimbotSilentAimMode` | Aimbot: Silent aim mode |
| `aimbotAimAt` | Aimbot: Aim at |
| `aimbotTargetAnimals` | Aimbot: Target animals |
| `aimbotTargetPolice` | Aimbot: Target police |
| `aimbotTargetPeopleInVehicles` | Aimbot: Target people in vehicles |
| `aimbotNoRecoil` | Aimbot: No recoil |
| `aimbotNoSway` | Aimbot: No sway |
| `bulletsExplosiveBullets` | Bullets: Explosive bullets |
| `bulletsOneShotKill` | Bullets: One shot kill |
| `bulletsRapidFire` | Bullets: Rapid fire (hold R2) |
| `bulletsFireAmmo` | Bullets: Fire ammo (hit point burns) |
| `bulletsBulletType` | Bullets: Bullet type |
| `funGunsTeleportGun` | Fun guns: Teleport gun |
| `funGunsShootVehicles` | Fun guns: Shoot vehicles |
| `funGunsGravityGun` | Fun guns: Gravity gun (hold R2) |
| `funGunsBlackHole` | Fun guns: Black hole |
| `funGunsBlackHoleStrength` | Fun guns: Black hole strength |
| `funGunsShootPeds` | Fun guns: Shoot peds |
| `funGunsShootAnywhere` | Fun guns: Shoot anywhere |
| `funGunsSuperPunch` | Fun guns: Super punch |
| `funGunsPunchPower` | Fun guns: Punch power |
| `funGunsExplosivePunch` | Fun guns: Explosive punch |
| `funGunsOneHitKill` | Fun guns: One hit kill (melee) |
| `radioRadioOnFoot` | Radio Menu: Radio on foot (headphones) |
| `radioVolume` | Radio Menu: Volume (%) |
| `radioAirPlayStationOnTheWheel` | Radio Menu: AirPlay station on the wheel |
| `radioAirPlayAutoPause` | Radio Menu: AirPlay: auto pause |
| `radioLeonidaPlayerOnTheWheel` | Radio Menu: Leonida Player on the wheel |
| `radioShuffle` | Radio Menu: Shuffle |

## Not saved on purpose

| Group | Why |
|---|---|
| Settings, Theme, Layout, Hotkeys, language file | Their own files (theme.cfg, layout.cfg, hotkeys). |
| VI-Patches page | vipatch.cfg (its rows shared with other pages, e.g. No dark edges, First person, are saved there). |
| Debug pages (Preview, ESP, To test), co-op / online | Test tools; online / co-op are off in releases. |
| Player Model pages, Soft swap, outfit presets, wardrobe / body shape | Model and outfit state: they have their own presets. |
| Stats Menu | The story save's own values (relationship, attributes, cash), not menu options. |
| Stance & wheels, paint colour / finish, dirt, Open doors, Alarm, Handling | Put once on the car you sit in; the car keeps them. |
| World -> Chaos & Zombies and Sky & Physics, Crazy traffic, Magnet / Pinball mode, Drunk mode, Light aura (the old Fun Menu), Alien & UFO, Particles, Spooner extras, Test Menu peds / objects / looped FX, Bodyguard other peds / player actions, EMP mode, open doors of parked cars, collision bomb, car on fire, spin, carry nearest car, damage pack | Spawn or loop on other peds, props, cars or the world, or hold their handles. |
| No clip, walk through walls, slow motion, Superman, freeze position, Walk on water / air page, auto-drive, freeze vehicle, Test Menu camera modes | Move or freeze the player or take the camera at load. |
| Time Menu: Hour / Minute | They follow the game clock: saving them would set the clock back at every start (Freeze time is saved). |
| Lists whose Cross runs an action (Set wanted stars, Add cash, Door, Trick...) | Their value is the action's argument; actions never run from the file. |

A key the menu does not know (a newer menu's, a typo) stays in the file and is ignored. Saving keeps every key it does
not write, sorted by name, 2-space indent; the write goes to a temp file and is then renamed, so a crash never leaves
half a file. If the file is not valid JSON, the loader neither applies nor overwrites it: `loader.log` says the line
and column.

An older loader (before this version: "loader update needed"), a hot-reloaded menu without the loader's helper, or
safe mode: nothing is read or written.
