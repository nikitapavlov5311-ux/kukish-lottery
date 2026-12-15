[app]
title = Lottery
package.name = mylottery
package.domain = org.example
source.dir = .
source.include_exts = py,json
version = 0.1

requirements = python3,kivy==2.3.2

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# ⬇ ФИКС: жёстко задаём версии SDK/build-tools
android.api = 34
android.minapi = 21
android.ndk_api = 21
android.build_tools_version = 34.0.0
android.archs = arm64-v8a, armeabi-v7a
android.ndk = 25b

log_level = 2
warn_on_root = 1

[buildozer]
log_level = 2
warn_on_root = 1