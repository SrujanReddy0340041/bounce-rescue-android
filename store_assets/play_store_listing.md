# Bounce Rescue — Google Play Store Listing & Local Build Guide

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

- **Category:** Games → Arcade
- **Data Safety Answers:** Does your app collect or share any required user data types? → **No**
- **Ads Declaration:** Contains ads? → **No**

## 2. 100% Local Windows Build (Every Time — No GitHub Actions!)

Run inside `c:\temp\Arnav\bounce_rescue_android`:
```powershell
.\build_local.ps1
```
This builds both:
- `dist\bounce-rescue-release.aab` (Google Play Store upload bundle)
- `dist\bounce-rescue-debug.apk` (direct install on your Android phone for testing)

### Sign Your Release `.aab` Locally
1. Create your private signing key once:
   ```powershell
   .\generate_keystore.ps1
   ```
2. Sign your `.aab` with `jarsigner`:
   ```powershell
   jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 -keystore bounce_rescue_release.keystore dist\bounce-rescue-release.aab bouncerescue
   ```
   *(Or create a local, gitignored `keystore.properties` file and `.\build_local.ps1` will auto-sign every build!)*

## 3. Google Play Console Upload
1. Register at https://play.google.com/console ($25 one-time fee + ID verification).
2. Create the app, paste the listing copy above, upload the icon/banner/screenshots from `assets/` and `store_assets/`, upload your signed `dist\bounce-rescue-release.aab`, and start Closed Testing!
