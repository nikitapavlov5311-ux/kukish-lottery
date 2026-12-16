[app]
title = Lottery Premium
package.name = lottery_premium
package.domain = org.lottery

source.dir = .
source.include_exts = py,png,jpg,kv,json,txt
source.exclude_exts = pyc,pyo,gitignore,md

version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

# Android configuration
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 24
android.buildtools = 30.0.3
android.use_aapt2 = True

# Your app reads and writes players.json, requiring storage permissions
android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.storage = true

# Debug build (GitHub Actions artifacts can be installed directly)
android.debug = 1

[buildozer]
log_level = 2
warn_on_root = 1
