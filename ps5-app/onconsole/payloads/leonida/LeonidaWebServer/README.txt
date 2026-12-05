Leonida Web Server
==================
The "Web Broweser" app in the game's phone shows real web pages (JavaScript, video pages, logins).
The pages are drawn by a browser engine on a PC in your home network and sent to the PS5 as pictures.
This folder is that server. It runs on Windows, macOS and Linux.

You need
--------
- A PC in the same network as the PS5 (cable or Wi-Fi).
- Node.js 20 or newer (LTS): https://nodejs.org
- Internet on the first start: the server fetches its browser engine once
  (Google's "Chrome for Testing" headless shell, about 100 MB, into the "browser" folder here).
  Nothing is installed system-wide. Delete this folder and everything is gone.

Start
-----
Windows:  double-click  Start-Windows.bat   (allow it in the firewall window: private networks)
macOS:    double-click  Start-macOS.command (first time: right-click > Open), or in Terminal:  sh start.sh
Linux:    sh start.sh

When it says "Ready" it has written the file  webrender.cfg  into this folder.

On the PS5
----------
1. Copy  webrender.cfg  to  /data/leonida/webrender.cfg  (FTP, the same way as your MP3s).
2. Restart the game and send the Leonida loader.
3. Open the phone in the game, pick the Web Broweser tile.
   In the menu: Game Mods Menu > Web Broweser (phone app) must be on.
Keep the server window open while you play. One PS5 at a time.

If the PC's address changes (new router, other Wi-Fi) start the server again and copy the new webrender.cfg.

Good to know
------------
- The file  webrender.token  is the password between your PS5 and this server. Do not share it or webrender.cfg.
- Use it in your home network only. Do not open port 9050 to the internet.
- Pages open from this PC's internet connection. The server blocks pages from reaching devices in your home network.
- The engine starts with a clean profile every time: logins are forgotten when the server stops.

Problems
--------
- "port 9050 is in use": the server is already running in another window.
- The phone shows no page: check that the PC's address in webrender.cfg (host=) is right; if the PC has several
  network cards, start with the right one:  set WR_HOST=192.168.x.x  (Windows) /  WR_HOST=192.168.x.x sh start.sh
- No internet on the first start: the server tries a browser installed on the PC (Chrome, Edge, Chromium, Brave).
  That can leave the phone empty on some PCs. Start again with internet so the engine can be fetched.
- Loader log on the PS5: /data/leonida/loader.log (lines starting with "webrender:").
