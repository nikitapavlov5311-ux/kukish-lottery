[app]

# Название приложения
title = LOTTERY
package.name = lottery
package.domain = org.example

# Исходный код находится рядом с buildozer.spec
source.dir = .
source.include_exts = py,json,png,jpg,jpeg,kv,atlas,ttf,otf

# В проекте используются только стандартная библиотека Python и Kivy
requirements = python3,kivy==2.3.1

# Экран приложения
orientation = portrait
fullscreen = 0

# Android
android.api = 35
android.minapi = 23
android.ndk = 27c
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

# Сборка
[buildozer]
log_level = 2
warn_on_root = 1
