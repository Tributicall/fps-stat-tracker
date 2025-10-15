[app]
title = FPS Stat Tracker
package.name = fpsstattracker
package.domain = org.example.fpsstattracker

source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = src, tests, __pycache__

version = 1.0
requirements = python3,kivy==2.1.0,plyer,requests

# Lägg till dessa för bättre APK (valfritt):
# icon.filename = %(source.dir)s/icon.png
# presplash.filename = %(source.dir)s/presplash.png

[buildozer]
log_level = 2

[android]
api = 33
minapi = 21
ndk = 25b
accept_sdk_license = True
# Lägg till arkitekturer för bredare kompatibilitet:
arch = armeabi-v7a,arm64-v8a