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

android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 24

# Key changes: do not skip updates, lock stable build-tools
android.skip_update = False
android.build_tools_version = 35.0.0
android.accept_sdk_license = True

android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.storage = true

android.debug = 1

[buildozer]
log_level = 2
warn_on_root = 1
