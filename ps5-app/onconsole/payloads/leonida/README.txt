Leonida Menu v0.7.1
===================
GTA VI story mode on PS5. Game 01.002.001. Loader 1.9.

Back up your story save before you start. If you are updating from v0.7,
close GTA VI completely before using the new loader. Your existing settings
and translations can stay in /data/leonida.

In this folder
--------------
LeonidaLoader_v0.7.1.elf   Leonida Menu and its loader
CHANGELOG.txt              Changes since v0.7
CONFIG.md                  Saved settings
TRANSLATING.md             How to translate Leonida
language.json              Updated English translation template
XML_COMMUNITY.md           Shareable outfits, cars, maps and other files
XML_TELEPORTS.md           Saved teleport locations
LeonidaWebServer/          Optional PC server for the in-game phone browser
LUA_LICENSES.txt           Lua and Luau license notices

Start
-----
1. Run your jailbreak with an ELF loader on port 9021 and ps5debug.
2. Send LeonidaLoader_v0.7.1.elf to the PS5 on port 9021. For Close game fix,
   send it from the home screen or title screen, before story mode loads.
3. Enter story mode and wait for the welcome message.
4. Open Leonida with the buttons shown in that message (R3 + D-pad Right by default).
5. Open VI2GETHER with L2 + R2 + Triangle. VI2GETHER is experimental.

Your first Lua or Luau mod
--------------------------
Leonida SDK is optional. Get the SDK ZIP from the repository below, extract
it on your computer and open api/explorer.html in your browser.
https://github.com/xS3Cx/Leonida-SDK-PS5

1. Choose Create a mod. Under Start with, pick Base Menu and keep Luau.
2. Name your mod, choose Create mod, then Export for PS5. Review the actions
   before you approve them. Save project makes an editable backup instead.
3. Extract the PS5 ZIP. Copy the script and its matching .grant file to
   /data/leonida/plugins/lua4u/ on the PS5. Keep their names unchanged.
   The .grant file records the actions you approved for that exact script.
   Only use mods you trust. Export again if you change the code.
4. In story mode, open Plugin Loader Menu > Lua/Luau Plugins Menu.
   Choose Refresh list, select your script and choose Start script.
5. Close Leonida. Hold L1 and press R3 to open Base Menu. Use the D-pad
   to navigate, Cross to select and Circle to go back.

Use Reload script after updating the exported files. Choose Stop script
to turn off a mod. Existing PC mods may need changes to work on PS5.

Good to know
------------
- The menu keeps its files in /data/leonida on the PS5.
- To translate the menu, copy your filled-in language.json to /data/leonida/lang/language.json.
- Mission Replay and save-changing options in Weapon Menu > Inventory can change story data. Back up your save first.
- The circular minimap is experimental and may not fit every HUD layout.
