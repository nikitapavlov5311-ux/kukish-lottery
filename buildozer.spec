
[app]

# Название приложения
title = LOTTERY

# Идентификатор приложения
package.name = lottery
package.domain = org.example

# Версия приложения (обязательно)
version = 1.0.0

# Папка с исходным кодом
source.dir = .

# Файлы, которые нужно включить в APK
source.include_exts = py,json,kv,png,jpg,jpeg,atlas,ttf,otf

# Исключаемые папки
source.exclude_dirs = tests,bin,.git,.github,.venv,venv

# Библиотеки Python
requirements = python3,kivy==2.3.1

# Настройки окна
orientation = portrait
fullscreen = 0

# Android SDK
android.api = 35
android.minapi = 23
android.ndk = 27c

# Поддерживаемые архитектуры
android.archs = arm64-v8a, armeabi-v7a

# Автоматическое принятие лицензии Android SDK
android.accept_sdk_license = True

# Разрешить резервное копирование данных
android.allow_backup = True

# Настройки сборки
[buildozer]

log_level = 2
warn_on_root = 1
