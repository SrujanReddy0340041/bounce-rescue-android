# Bounce Rescue — Google Play Store Listing & Upload Checklist

## 1. Ready-to-Paste Store Listing Copy

- **App Name:** Bounce Rescue
- **Short Description (79 / 80 chars):**
  Aim, bounce & break key locks across 100 levels to rescue 132 unique heroes!
- **Full Description:**
  Aim, shoot, and unleash unstoppable brick-breaking combos in **Bounce Rescue**!

  Every turn, a spinning sawblade, laser guillotine, spike crusher, or plasma drill inches closer to a trapped hero. Smash through packed neon blocks, detonate TNT chains, bend shots through Warp Portals, ricochet off Zap Bumpers & 45° ramps, and shatter every KEY lock before time runs out!

  **FEATURES**
  - **100 Packed Levels Across 10 Neon Worlds** — plus both **HARD** and **NIGHTMARE (2× Coins)** campaigns!
  - **132 Completely Unique Rescue Heroes** — dragons, cyber mechs, ninjas, wizards, knights, phoenixes, astronauts, unicorns, samurai, and more—zero repeats!
  - **20 Twin Rescue Bonus Levels** — woven right into the campaign: save TWO heroes at once for massive coin jackpots!
  - **20 Epic Boss Battles** — gliding bosses with Gold 2× Crit Cores all the way up to Level 100: Infinity Emperor!
  - **48 Animated Ball Skins** — unlock Classic, Epic, Mythic, Legendary, and 12 God-Tier Ultra Legendary skins!
  - **Power-Up Shop & Arcade Surprises** — Golden Piñata blocks, Mystery `?` blocks, Gliding Star Targets, 2× Fireballs, Split Multiballs, and 20× Rainbow Fever Auto-Cannons!
  - **100% Offline** — no ads, no forced accounts, pure arcade fun.

- **Category:** Games → Arcade
- **Data Safety Answers:** Does your app collect or share any required user data types? → **No**
- **Ads Declaration:** Contains ads? → **No**

## 2. How to Finish Step 2 (Build Signed `.aab`) & Step 3 (Google Play Account)

### Generate Your Private Release Keystore (1 command on this PC)
Run in PowerShell inside `c:\temp\Arnav\bounce_rescue_android`:
```powershell
.\generate_keystore.ps1
```
Keep `bounce_rescue_release.keystore` and your password backed up safely!

### Build the `.aab` (Pick Either Way)
- **Fastest (No WSL install needed — GitHub Cloud Build):**
  1. Create a new GitHub repository and push the `bounce_rescue_android` folder.
  2. (Optional) Add GitHub Secrets (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`) or download the unsigned `.aab` artifact and sign it locally with `jarsigner`.
  3. Run the **Build Bounce Rescue Android AAB** workflow in the **Actions** tab and download the `.aab`!
- **Local on Windows (via WSL2 Ubuntu):**
  1. Run `wsl --install` in an Admin PowerShell and reboot.
  2. Open Ubuntu, `cd /mnt/c/temp/Arnav/bounce_rescue_android`, and run `bash build_wsl.sh`.

### Register Google Play Developer Account (Step 3 — Must Be Done By You)
1. Go to https://play.google.com/console and sign in with your Google Account.
2. Pay the **$25 one-time** Google Play Developer registration fee and verify your ID.
3. Click **Create App**, paste the Store Listing above, upload the graphics from `assets/` and `store_assets/`, upload your signed `.aab`, and start Closed Testing!
