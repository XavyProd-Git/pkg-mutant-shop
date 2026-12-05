Leonida Menu v0.6
=================
Mod menu for GTA VI story mode on a jailbroken PS5.
Game 01.002.001. Tested on firmware 11.40 and 13.42. Loader 1.9.

In this folder
--------------
LeonidaLoader_v0.6.elf   the menu. This is the only file the PS5 needs
CHANGELOG.txt            everything new since v0.5b
CONFIG.md                the settings file (config.json) explained
TRANSLATING.md           how to translate the menu
language.json            every menu text, ready to fill in for your language
XML_COMMUNITY.md         shareable files: teleports, outfits, cars, maps
LeonidaWebServer/        PC server for the "Web Broweser" phone app (read its README.txt)

Start
-----
1. Run your jailbreak with an ELF loader (port 9021) and ps5debug.
2. Send LeonidaLoader_v0.6.elf to the PS5, port 9021.
   For "Close game fix", send it from the home screen or the title screen, before story mode loads.
3. Load story mode. The PS5 shows "Leonida: Menu v0.6 loaded".
4. Open the menu: R3 + Right.

Good to know
------------
- The menu keeps its files in /data/leonida on the PS5. Files from older versions are moved into the new folders by themselves.
- Translation: copy your filled-in language.json to /data/leonida/lang/language.json (FTP).
- Mission Replay and the save-changing options in Weapon Menu > Inventory change story data. Back up your save first.
- ViceOnline is a test version for exploring with a friend. Read the note at the top of its menu.
