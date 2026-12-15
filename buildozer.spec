[app]
title = Kukish Lottery
package.name = kukishlottery
package.domain = org.example
source.dir = .
source.include_exts = py,json
version = 0.1

requirements = python3,kivy==2.3.2

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

android.api = 33
android.minapi = 21
android.ndk_api = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a

# ⬇ КЛЮЧЕВОЙ ФИКС: buildozer не трогает уже установленный SDK
android.skip_update = True

log_level = 2
warn_on_root = 1

[buildozer]
log_level = 2
warn_on_root = 1
