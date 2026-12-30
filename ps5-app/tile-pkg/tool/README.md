# The PS5 home-screen tile

`ps5-app/onconsole/tile/pms-tile.pkg` is the tile the PS5 app installs when the console has none (`tile_install`,
`payload_bootstrap`). It is a Media-tab shortcut (`deeplinkUri http://127.0.0.1:8710/`, category 65536) with:

| File (`ps5-app/tile-pkg/src/sce_sys/`) | What the home screen does with it |
|---|---|
| `icon0.png` 512 x 512 | the tile's icon |
| `pic0.png` 1920 x 1080 | the background behind the focused tile (made by `tools/make_tile_art.py`) |
| `pic1.png` 1920 x 1080 | the background while the app starts |
| `param.json` | title, content id, deeplink, category; `contentVersion` is what the console's Information page shows |

The pictures are rendered at 3840 x 2160 and kept at 1920 x 1080: the builder turns each into a BC7 texture, and two
4K textures (16 MB) would not fit the PS5 ELF's 62 MiB limit, which carries this package.

## Building it

1. Fetch the builder library, LibProsperoPKG **v3.0** (packages of 2.6.0 and older are refused by current kstuff):

       git clone --depth 1 --branch v3.0 https://github.com/SvenGDK/LibProsperoPKG ps5-app/tile-pkg/lpp

2. Make the art if it changed: `python tools/make_tile_art.py ps5-app/tile-pkg/src/sce_sys/icon0.png <out>` writes
   4K `pic0.png` and `pic1.png`; scale them to 1920 x 1080 into `ps5-app/tile-pkg/src/sce_sys/`.
3. Build and check (needs the .NET 10 SDK):

       cd ps5-app/tile-pkg/tool
       dotnet run -c Release -- ../src <out folder>
       dotnet run -c Release -- --validate <out folder>/IV0000-PKGM00001_00-PKGMUTANTSHOP001-A0100-V0100.pkg

   The validator must say `ACCEPTED=True WARNINGS=False` and `CHECKSUMS=True`. The builder writes
   `requiredSystemSoftwareVersion` and `sdkVersion` as `0x0200000000000000` (system software 2.00) into the package's
   param.json; the source keeps zeros. Installed on 13.60 and 14.42 (2026-12-28) the console's copy of `pic0.png` is
   byte-identical to the source.
4. Copy the package over `ps5-app/onconsole/tile/pms-tile.pkg` and build the PS5 app.

## Putting a new tile on a console

The app only ever installs a MISSING tile. Installing a package over an installed one is the operation that once
crashed the console's installer queue (every install after it stuck at 0 %, CHANGELOG 3.x, "AppPrepareOverwriteByPackage"),
so nothing here does it by itself. To get a new tile: delete PKG MUTANT SHOP from the home screen once (Options >
Delete - it holds no data), then start PKG MUTANT SHOP from Payload Manager: it puts the new tile back. The marked
`POST /api/tile/install?force=1` route exists for diagnostics only.
