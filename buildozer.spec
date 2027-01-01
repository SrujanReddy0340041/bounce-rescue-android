[app]

# (str) Title of your application
title = Bounce Rescue

# (str) Package name
package.name = bouncerescue

# (str) Package domain (change to your own unique reverse-domain before uploading!)
package.domain = com.arnav.games

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,ttf,json

# (list) Directories to exclude from the Android bundle
source.exclude_dirs = tests, bin, .git, store_assets, .github

# (str) Application versioning
version = 1.0.0

# (list) Application requirements
requirements = python3,pygame

# (str) Presplash & App Icon
presplash.filename = %(source.dir)s/assets/presplash.png
icon.filename = %(source.dir)s/assets/icon_512.png

# (str) Supported orientation (portrait)
orientation = portrait

# (bool) Fullscreen
fullscreen = 1

# Android specific
android.permissions = VIBRATE
android.api = 35
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.release_artifact = aab
android.debug_artifact = apk
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
