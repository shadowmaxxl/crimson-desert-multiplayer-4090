# Crimson Desert Multiplayer Mod (build 4090)

Ready-to-use co-op mod files for **Crimson Desert** (Steam), packaged for the game build this was tested against.

- **Game build target:** `1.0.0.4090` / Steam `buildid 27471360`
- **Game executable PE timestamp:** `0x6B2386B5`
- **Mod base:** `itschaoticdev/cdmp` fork (port-4090, `cdmp 0.5.119`)

> This is an unofficial mod. Use at your own risk. Back up your saves before first use.

## What’s in this repo

- `mod/cdmp.asi` — the multiplayer mod (built for the build above)
- `mod/winmm.dll` — Ultimate ASI Loader (loads `cdmp.asi`)
- `mod/cdmp.ini` — default config (Steam co-op, English)

## Install

1. **Close the game**.
2. Open your Crimson Desert install folder, then `bin64/`:
   - Linux/Steam: `<SteamLibrary>/steamapps/common/Crimson Desert/bin64`
   - Windows: `C:\Program Files (x86)\Steam\steamapps\common\Crimson Desert\bin64`
3. Copy these files into `bin64/`:
   - `mod/cdmp.asi`
   - `mod/winmm.dll`
   - `mod/cdmp.ini`
4. **Linux / Proton only:** add this Steam Launch Option (don’t remove your existing options, just add it):

   ```text
   WINEDLLOVERRIDES="winmm=n,b" %command%
   ```

   If you already have launch options, keep them and separate with spaces (not `|`).

5. Launch the game.

## How to play with a friend (Steam)

Both players must:
- be Steam friends, online (not Offline Mode)
- be on the **same Crimson Desert game build**
- use the **same mod files**

### Host
In `bin64/cdmp.ini`:

```ini
[general]
player_name=YourName

[net]
transport=steam
role=host

[steam]
peer_steamid=
```

Launch first and load into the world.

### Guest
In `bin64/cdmp.ini`:

```ini
[general]
player_name=FriendName

[net]
transport=steam
role=guest

[steam]
peer_steamid=HOST_STEAMID64
```

Set `peer_steamid` to the host’s 17-digit SteamID64 (recommended). If only one friend is playing Crimson Desert, leaving it blank may auto-detect.

Launch after the host is in-game.

### How to confirm connection
- Press **F8** to toggle the in-game panel.
- Connected: `Network: connected to '...' (xx ms)`
- Not connected: `Network: looking for the other player...`
- Check `bin64/cdmp.log` for `Steam: session ... is connected` and `Co-op: connected to ...`

## Uninstall / disable

Remove or rename these files from `bin64/`:
- `cdmp.asi`
- `winmm.dll`
- `cdmp.ini`

(Any `cdmp*.log` / `cdmp_packets_*` files can also be deleted.)

This does not remove game files or saves.

## Notes / safety

- Back up saves before first use.
- `cdmp.ini` has `save_backup=1` by default (the mod makes save backups).
- Do **not** commit your personal `cdmp.ini` with your SteamID/name/log captures if you don’t want them public.
- This mod is build-specific. If the game updates, the mod may stop working until ported.

## Credits / license

- Original mod: [ByJunter/CrimsonDesertMultiplayer](https://github.com/ByJunter/CrimsonDesertMultiplayer)
- Maintained fork used for this port: [itschaoticdev/cdmp](https://github.com/itschaoticdev/cdmp)
- See `CREDITS.md`, `LICENSE` (GPL-3.0), and `THIRD-PARTY-NOTICES.txt`.

Not affiliated with or endorsed by Pearl Abyss. Crimson Desert is a trademark of Pearl Abyss Corp.
