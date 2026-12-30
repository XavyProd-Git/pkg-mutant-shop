# XML Community Menu: outfits, garage cars and model favorites as files

Besides Saved locations (`XML_TELEPORTS.md`), the menu keeps three more kinds of things as one XML file each, so
there is no slot limit and players can share them:

| Folder | What | Menu pages |
|---|---|---|
| `/data/leonida/xml/outfits/` | an outfit: the model, the ready outfit it was built on and every worn item (clothes, hair, face, tattoos, body) exactly as **Outfit presets** saves a slot | Player Model Menu -> Outfit presets -> **Saved outfits (XML)**; Main Menu -> XML Community Menu -> **Outfits** |
| `/data/leonida/xml/garage/` | Model and fitted appearance, including paint, finish, wheels, tyre colour and sidewalls, lights, neon, stance, livery, plate design, text, dirt and tyre smoke | Vehicle Menu → Garage Menu → **Saved cars (XML files)** or XML Community Menu → **Garage** |
| `/data/leonida/xml/favorites/` | a list of models (Model Changer favorites) | Player Model Menu -> **Model favorites (XML)**; XML Community Menu -> **Model favorites** |
| `/data/leonida/xml/spooner/maps/` | an Object Spooner map: every object, ped and car you spawned, each at its place with its rotation, scale, freeze / visible / collision / invincible settings and attachments | Object Spooner Menu -> **Saved maps (XML)**; XML Community Menu -> **Spooner maps** (see "Spooner maps and vehicles" below) |
| `/data/leonida/xml/spooner/vehicles/` | a vehicle build: your car with its whole look + everything attached to it (offsets, rotations, scale), the car / player invisible | Object Spooner Menu -> **Saved vehicles (XML)**; XML Community Menu -> **Spooner vehicles** |

The loader creates the folders. **Share:** copy a file from the folder to a friend; they copy it into the same folder
on their PS5 by FTP and press **Reload folder** (or open the page again). A file is only read by the loader's helper
(the game is sandboxed): with an older loader the pages say `loader update needed`.

## File name

The menu names a new file `<name>_by_<author>.xml`, for example `Beach day_by_AlexZero.xml`. Only A-Z / a-z, digits,
spaces, `-` and `_` are kept in the file name (anything else becomes `_`, each part at most 40 characters); a taken
name gets ` (2)`, ` (3)` ...: nothing is ever overwritten. The file name is only a label: the menu shows `name` and
`author` from inside the file (a file without `name` shows its file name). Names starting with `.` are ignored.

## Formats

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- Leonida Outfit (XML_COMMUNITY.md). Share it: copy this file into /data/leonida/xml/outfits/ -->
<Outfit version="1" name="Beach day" author="AlexZero" model="0x3907B800D6180FB1" base="0x1A2B3C4D">
  <Item hash="0x12345678" variant="0x9ABCDEF0"/>
  <Item hash="0x0BADF00D" variant="0x00000000"/>
</Outfit>
```

```xml
<Vehicle version="1" name="Komodo GT" author="AlexZero" model="0x1122334455667788" neon="2">
  <Part hash="0x12345678"/>
</Vehicle>
```

```xml
<Favorites version="1" name="Gang members" author="AlexZero">
  <Model hash="0x3907B800D6180FB1"/>
</Favorites>
```

| Attribute | |
|---|---|
| `name`, `author` | Shown in the menu ("Beach day  by AlexZero"); UTF-8, up to 31 bytes (longer is cut), `&` as `&amp;`, `<` as `&lt;`, `"` as `&quot;`; bytes that are not valid UTF-8 show as `?`. |
| `model` | Outfit / Vehicle: required, the game's 64-bit model hash (what the menu saves). An outfit of a model the Model Changer does not list, or a car the Vehicle spawner does not list, is not loaded. |
| `base` | Outfit: the ready outfit (name hash) the look is built on. Optional: without it (or when it is not one of the model's outfits) the items are put on over the model's current outfit, like an old preset. |
| `neon` | Vehicle: optional, 0 = off, 1-10 = the Neon underglow colours in menu order (Red, Green, Blue, Pink, Purple, White, Cyan, Yellow, Orange, Rainbow). |
| `hash` | Every `<Item>` / `<Part>` / `<Model>`: required, not 0. Items and parts are 32-bit, models 64-bit. |
| `variant` | `<Item>`: optional, the item's variant (missing or 0 = the default one). A variant the game does not list for that item (or its parent items) is dressed as the default one (`menu.log`: "variant ... not listed"). |
| `version` | `1` = this format. Not required. |
| `<Part hash="0xFEECkvvv"/>` | The menu reads a tag only if the game has no part with that hash. For instance, `0xFEEC40D2` exists in the shop catalogue. Tags 9, A, B and C hold two plate characters each. The first is in the high six bits of vvv. Space is 0, digits 0–9 are 1–10 and A–Z are 11–36. The menu skips incomplete, duplicate or invalid pairs as a group. |
| `<Part hash="0xFEECDvvv"/>` | The bottom four bits hold Tyre smoke FX in menu order (0 Off, 1–11 colours). The remaining bits hold the exterior dirt percentage, 0–100 or 127 for unavailable. Files without this tag leave the player's smoke and dirt settings alone. |
| Legacy handling tags | Numbered garage slots still keep handling. Older XML can include 0–7 for the handling sliders, 8 for top speed and F for the handling marker. New XML saves and exports omit these settings, nitro, vehicle protection and performance upgrades. |
| `<Item hash="0xF0F1....">` | Outfit: not a piece of clothing but the outfit's tag maps and size value as the game captures them (menu v0.5b1+; no game item has a hash in 0xF0F10000-0xF0F103FF). Keep them after the items and do not edit them: a damaged block is ignored as a whole. Older menus would try to dress them as items. |

Numbers are decimal or `0x` hex (a leading zero is still decimal: `0012` = 12). Each entry must be a self-closing element (`<Item .../>`); comments, other
attributes and other elements are ignored. At most 255 items (outfit), 250 parts (car) or 4096 models (list; the
menu itself writes lists of up to 255).
A file the helper cannot read (over 64 KB, a favorites list over 1 MB (v0.7; 64 KB before), no root element, a root element that is not closed, a missing / bad /
zero hash, too many entries, no model) is skipped and counted (`files (bad ones: loader.log): N`); `loader.log`
names the first such file and why. Up to 200 files are listed per folder, sorted by name; with more, a "More files
not shown" row says how many are left out.

Everything from a file is checked against the game before use: the model against the Model Changer / Vehicle
spawner lists, car parts against the game's part registry (only parts the game knows go on, each in its own
category), outfit items against the game's item maps (an entry that is in neither, for example a ready outfit's
kit, goes through the game's own checked outfit "add", never straight into the outfit), list models against the
Model Changer list (unknown ones are left out).

## Menu rows

| Row | What it does |
|---|---|
| Save current outfit / Save current car / Save my favorites as a list | Asks on the PS5 keyboard for the name, then the author (it starts with the last author you typed; shared with Saved locations), then writes a new file. Cancel = nothing saved. The outfit is the one you wear (the same capture as Outfit presets "Save current outfit here"); the car is the one you sit in; the list is the Model Changer's Favorites. Saving the very same thing again under the same name and author writes nothing. |
| Cross on an outfit | **Load on me** (default: the outfit's model first, then the outfit, like "Load (model, then outfit)"; "Undo last change" puts the previous one back), **Load on the other protagonist** (Jason / Lucia when they wear that model), **Load on the Spooner ped** (the ped the Spooner editor selected last), **Load on a bodyguard** (the first bodyguard of that model) or **Delete** (the file is removed). Other peds need the outfit's model: an outfit is made of that model's parts. |
| Cross on a car | **Spawn** (the Vehicle spawner with your Spawn options, then the saved look, checked 3 times 1 s apart) or **Delete**. |
| Cross on a list | **Open** (its models: Cross = become that model, Square = star it in your Model Changer Favorites), **Add to my favorites** (all its models into the Model Changer's Favorites, up to 230) or **Delete**. |
| Export the 20 preset slots / Export the 10 slots | Writes every used old slot (Outfit presets / old Garage) as a file, "Outfit slot 3" / "Garage slot 3" by the last author (the garage: the bank shown; bank 2 is "Garage slot 11" to "20", and so on). The old slots stay as they are. A second export adds nothing (the same records are there already). |
| Old garage slots (Garage page; the same page is Vehicle Menu -> Garage Menu) | The numbered slots of earlier versions, now 10 banks of 10 (Garage bank 1 = `/data/leonida/config/garage.cfg` as it always was, banks 2-10 = `garage_2.cfg` .. `garage_10.cfg` next to it, the same format: a file can be renamed into any bank over FTP, it is read when its bank is picked): Garage bank, Garage slot, In this slot, Save current car here, Spawn saved car, Clear this slot, Garage file. |
| Reload folder | Lists the folder again (also done each time the page opens). Its value: `files: 8`, `files (bad ones: loader.log): 8`, `loader update needed`, `needs the loader's helper`, or `file error N` (`loader.log` says why; 3 = that file is no longer in the folder: the list is read again). |

The Outfit presets numbered slots (`outfits.cfg`) and the Model Changer Favorites keep working as before.

## Spooner maps and vehicles

The Object Spooner can save what you built and load it again, or share it like the other files. Two kinds:

- **Map** (`/data/leonida/xml/spooner/maps/`): everything the Spooner spawned (its Manage Entity Database list:
  objects, peds / animals, the cars the Vehicle Menu spawned), each at its world position. Not in a map: stash bags
  (they hold money), Raining animals and props another feature is using (walk tiles, jetpack...).
- **Vehicle build** (`/data/leonida/xml/spooner/vehicles/`): the car you sit in (on foot: the car open in the Spooner
  editor) with its whole look, exactly as the Garage saves a car, plus every Spooner entity attached to it
  ("Attach to: My vehicle"), and whether the car and you are invisible.

### How to use it

1. Build something: Object Spooner Menu -> Spawn Entity Into World, then Manage Entity Database -> an entity -> its
   editor: Manual Placement (position / rotation), Attachment (Attach to: Me / My vehicle, bone, collision while
   attached), Freeze, Collision, Visible, Invincible, Scale %. For a vehicle build: get into the car (Vehicle Menu ->
   Spawn, or any car the Vehicle spawner lists), then attach objects to "My vehicle". Self Menu -> Stealth &
   invisibility -> Invisible hides you; the car's own Visible row (its editor) hides the car only.
2. Save: Object Spooner Menu -> **Saved maps (XML)** -> **Save all spawned as a map**, or **Saved vehicles (XML)** ->
   **Save my car + attachments** (the same pages are in the XML Community Menu). Type the name, then your author name
   on the PS5 keyboard. The file appears in the list.
3. Load: on the same page, **Cross on a map / build** = **Spawn**, then Cross on the file.
   - A map comes back at its saved world places. If you are more than 200 m away, you are taken to the place where it
     was saved first (its `ReferenceCoords`), like Menyoo does. Its cars are put down empty (you are not seated in
     them and "Delete previous spawn" does not remove the last one).
   - A vehicle build: the car is spawned in front of you with your Vehicle Menu spawn options (Spawn inside, Delete
     previous spawn), gets its look, then every attachment is spawned and attached with its offset / rotation, scaled,
     hidden / frozen as saved. If the build was saved with you invisible, the Self Menu's **Invisible** turns on (turn
     it off there).
   - Peds (v0.7): a ped that was playing an animation when you saved (Animations Menu, Play on: Spooner ped / All
     Spooner peds, also the ones in Playing now) plays it again with the same Loop and Blend, and a ped whose look you
     changed (Outfit Changer on the Spooner ped, an XML outfit, a ready outfit) gets that look back. They are done one
     ped at a time after everything is placed (a second or two per dressed ped); the animations then show in
     Animations Menu -> Playing now (stop one / all there).
   - Everything loaded joins the Spooner's Manage Entity Database: open any entity to move / rotate / scale / detach /
     delete it; its editor shows the loaded settings (Attach to, offsets, Scale %, Visible...).
   - **Remove Entities -> Delete everything spawned** removes all Spooner objects, peds and cars (the car you sit in
     stays). Delete all objects / Delete spawned animals work as before.
   The Reload folder row then says `spawned: N`, or `spawned, some left out (menu.log, loader.log): N` when an entry
   could not be spawned (a model this game does not have, a full Spooner list) or the file had bad entries.
4. Share: copy the `.xml` by FTP from `/data/leonida/xml/spooner/maps/` or `.../vehicles/` (port 2121 of the PS5's FTP
   payload) and send it; your friend copies it into the same folder and presses **Reload folder**. Delete removes the
   file (Cross on a map / build = **Delete**, then Cross on the file).

Example files: `release/spooner_examples/`. With a loader older than this version the pages say
`loader update needed` (the helper reads and writes these files).

### Map file

Element names follow Menyoo's Spooner files (SpoonerPlacements / Placement / PositionRotation / Attachment), so a
modder knows the layout; model hashes are GTA VI's 64-bit ones and a car's look is the Leonida Garage's list of parts.
A Menyoo GTA V file does not load as is: GTA V model hashes do not exist in GTA VI (those entries are left out).

```xml
<?xml version="1.0" encoding="UTF-8"?>
<SpoonerPlacements version="1" name="Ramp park" author="AlexZero">
  <ReferenceCoords><X>-1155.7462</X><Y>-127.0007</Y><Z>2.0410</Z></ReferenceCoords>
  <Placement>
    <ModelHash>0x54FB846B4B7D7821</ModelHash>
    <Type>3</Type>
    <HashName>Bike_ramp</HashName>
    <InitialHandle>2</InitialHandle>
    <FrozenPos>true</FrozenPos>
    <IsVisible>true</IsVisible>
    <IsInvincible>false</IsInvincible>
    <IsCollisionProof>false</IsCollisionProof>
    <Scale>1.50</Scale>
    <PositionRotation><X>-1150.2</X><Y>-130.0</Y><Z>1.1</Z><Pitch>0</Pitch><Roll>0</Roll><Yaw>90</Yaw></PositionRotation>
    <Attachment isAttached="false"/>
  </Placement>
  <Placement>
    <ModelHash>0x81BDC927EE9C8D03</ModelHash>
    <Type>2</Type>
    <InitialHandle>1</InitialHandle>
    ...
    <VehicleProperties neon="0"><Part hash="0x12345678"/> ... </VehicleProperties>
    <PositionRotation>...</PositionRotation>
    <Attachment isAttached="false"/>
  </Placement>
  <Placement>
    <ModelHash>0x3907B800D6180FB1</ModelHash>
    <Type>1</Type>
    ... a dancing ped in her own outfit (v0.7):
    <PedProperties>
      <AnimActive>true</AnimActive>
      <AnimDict>0x672AD706</AnimDict>
      <AnimName>0x44E21C90</AnimName>
      <AnimLoop>true</AnimLoop>
      <AnimBlend>0.50</AnimBlend>
      <Outfit base="0x1A2B3C4D">
        <Item hash="0x12345678" variant="0x9ABCDEF0"/>
      </Outfit>
    </PedProperties>
    <PositionRotation>...</PositionRotation>
    <Attachment isAttached="false"/>
  </Placement>
  <Placement>
    ... a traffic cone on that car:
    <Attachment isAttached="true">
      <AttachedTo>1</AttachedTo>
      <CollisionWhileAttached>false</CollisionWhileAttached>
      <X>-0.6</X><Y>1.2</Y><Z>1.2</Z><Pitch>20</Pitch><Roll>0</Roll><Yaw>45</Yaw>
    </Attachment>
  </Placement>
</SpoonerPlacements>
```

### Vehicle build file

The root is the car; its attachments are inside `<SpoonerAttachments>`, each one a placement as in a map.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Vehicle version="1" name="Ramp truck" author="AlexZero">
  <ModelHash>0x81BDC927EE9C8D03</ModelHash>
  <Type>2</Type>
  <InitialHandle>1</InitialHandle>
  <FrozenPos>false</FrozenPos>
  <IsVisible>true</IsVisible>
  <IsInvincible>false</IsInvincible>
  <IsCollisionProof>false</IsCollisionProof>
  <PlayerInvisible>false</PlayerInvisible>
  <PlayerAlpha>0</PlayerAlpha>
  <VehicleProperties neon="0">
    <Part hash="0x12345678"/>
    ...
  </VehicleProperties>
  <SpoonerAttachments>
    <Attachment>
      <ModelHash>0x54FB846B4B7D7821</ModelHash>
      <Type>3</Type>
      <HashName>Bike_ramp</HashName>
      <InitialHandle>2</InitialHandle>
      <Scale>1.00</Scale>
      <PositionRotation>...</PositionRotation>
      <Attachment isAttached="true">
        <AttachedTo>VEHICLE</AttachedTo>
        <CollisionWhileAttached>false</CollisionWhileAttached>
        <X>0</X><Y>-1.5</Y><Z>0.6</Z><Pitch>0</Pitch><Roll>0</Roll><Yaw>180</Yaw>
      </Attachment>
    </Attachment>
  </SpoonerAttachments>
</Vehicle>
```

### Elements

| Element | |
|---|---|
| root `name`, `author` | As in the other kinds (shown in the list, up to 31 bytes). `version="1"` = this format. |
| `<ReferenceCoords>` `<X> <Y> <Z>` | Map: where the player stood when it was saved. Loading from more than 200 m away goes there first. Optional (missing or 0 0: no teleport). |
| `<ModelHash>` | Required, not 0: the game's 64-bit model hash (decimal or `0x` hex). An object must be an object model (a ped or car model given as Type 3 is refused), a ped must be a ped model, a car must be one the Vehicle spawner lists. |
| `<Type>` | Required: 1 ped / animal, 2 vehicle, 3 object (Menyoo's numbers). A vehicle build's root is a vehicle. |
| `<HashName>` | Optional label shown in Manage Entity Database (A-Z, a-z, 0-9, `_ . -`, up to 23 characters; other characters become `_`). |
| `<InitialHandle>` | Optional number naming the entry, so `<AttachedTo>` can point at it (any number, unique in the file). |
| `<FrozenPos>` | `true` / `false` (or 1 / 0): frozen in place. Default false. |
| `<IsVisible>` | `false` = hidden (only that entity: a hidden car still shows its driver and its attachments). Default true. |
| `<IsInvincible>` | Default false. The menu saves this flag for peds and objects. Older vehicle records still load. |
| `<IsCollisionProof>` | `true` = collision off (Menyoo's meaning). Default false. |
| `<Scale>` | Objects only: 0.1 - 10 (1 = normal size; the editor's Scale % / 100). Peds and cars always 1. |
| `<PositionRotation>` | `<X> <Y> <Z>` world position in metres (the map is about -12000..12000, height -200..3000), `<Pitch> <Roll> <Yaw>` degrees (-360..360). Used for entries that are not attached (and the car of a map). For attached entries and the build's car it is only information. |
| `<VehicleProperties neon="0-10">` + `<Part hash="0x..."/>` | Each vehicle, including trailers, uses the Garage appearance format above. Each car can hold 250 entries including tags. The file shares 2048 entries with ped outfits and animations. A model without parts keeps the parts it spawned with. |
| `<Attachment isAttached="true">` | Attached to `<AttachedTo>`: `PLAYER` (you), `VEHICLE` (map: the car you sit in when loading; build: the build's car) or the `<InitialHandle>` of another entry. `<Bone>` (PLAYER only): `root`, `skel_head`, `skel_spine3`, `skel_l_hand`, `skel_r_hand`, `skel_pelvis`. `<CollisionWhileAttached>` true / false. `<X> <Y> <Z>` offset from the parent in metres (-500..500), `<Pitch> <Roll> <Yaw>` degrees. `<BoneIndex>` (Menyoo) is ignored. In a vehicle build every attachment must be attached. |
| `<PlayerInvisible>`, `<PlayerAlpha>` | Vehicle build: true = the Self Menu's Invisible turns on when it is loaded, with that Invisible alpha % (0-100). |
| `<PedProperties>` | Peds only (v0.7; Menyoo's element), written only for a ped that plays something or wears another look. `<AnimActive>true</AnimActive>` + `<AnimDict>` + `<AnimName>`: the clip it plays, each a hash (`0x...`, what the menu writes) or the name as text (hashed like the game does: joaat, lower case), so a hand-made or Menyoo-style block works when the dictionary exists in GTA VI. `<AnimName>` 0 or empty = the dictionary's `base` clip, else its first. `<AnimLoop>` true / false (missing = true, as Menyoo plays them); `<AnimBlend>` seconds: up to 0.37 = Blend Off (0.25 s), up to 0.74 = Smooth (0.5 s), more = Very smooth (1 s). `<Outfit base="0x..."> <Item hash="0x..." variant="0x..."/> ... </Outfit>`: the ped's look, exactly an Outfit file's `base` and items (see above; at most 255 items, the 0xF0F1.... entries included). A dictionary this game does not have, or an outfit the game refuses, is skipped (`menu.log`); the ped still spawns. |
| Anything else | Ignored (Menyoo's `Dynamic`, `OpacityLevel`, `TaskSequence`, the GTA V parts of `PedProperties` such as `PedComps` / `PedProps` / `ScenarioName`, ... are skipped). |

### Limits and checks

- Per file: up to 72 entries, at most 32 objects, 32 peds and 8 vehicles (the Spooner keeps 32 / 32 / 8: loading more
  than that removes your oldest Spooner entities of that kind, as spawning does). A file up to 384 KB.
- A file that is not well-formed XML (an element not closed, `<![CDATA[`, a wrong root) is skipped and counted
  (`files (bad ones: loader.log): N`). Inside a good file, a bad **entry** is left out and the rest loads: no or bad
  ModelHash / Type, a number that is not a number (also `nan`, `inf`), a position outside the map, a rotation or
  offset out of range, Scale outside 0.1 - 10, too many of a kind, attached to an unknown InitialHandle, to an entry
  that was left out, or in a loop. `loader.log` names the first one ("entry 5 (Bike_ramp): the position is outside the
  map"), `menu.log` each entry the game refused (`sx: entry N model ... not spawned`).
- Peds: the animation and the changed look are saved (v0.7, `<PedProperties>`); a ped in its model's default look
  has no outfit in the file and comes back in that default. Not saved: a face clip, a Paired (ready) scene, a Sync
  play's shared origin (each ped's own clip is), scenarios / other tasks, a ped's weapon. A file made by an older menu
  loads as before; an older menu / loader ignores the new block. The peds' animation / outfit entries share the file's
  2048-entry pool with the cars' parts: when it is full, a ped is saved without its outfit (`menu.log`).
- The menu saves fitted cosmetics, including all three native neon sections, and captures the current paint colour during Rainbow paint. It omits temporary effects such as the paint cycle, siren, open doors and damage.
- The menu applies the saved plate text after the car finishes rebuilding. The text may take a few seconds to appear. Tyre smoke and the extra Neon underglow effect follow the loaded vehicle when you enter it. Leaving it restores your previous settings. Older saves cannot recover new fields they never recorded.
- A vehicle build's car comes back where the Vehicle spawner puts it (in front of you), not at its old place.

