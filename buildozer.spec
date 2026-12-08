[app]

title = BLOCKFALL
package.name = blockfall
package.domain = org.blockfall

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,wav,json
source.exclude_exts = spec,yml,yaml,md

version = 0.1
version.regex = __version__ = ['"](.*)['"]
version.filename = %(source.dir)s/main.py

requirements = python3,kivy

orientation = portrait
fullscreen = 0

author = David

#
# Android specific
#

android.accept_sdk_license = True

android.api = 35
android.minapi = 24
android.ndk = 28c
android.build_tools_version = 35.0.0

android.archs = arm64-v8a,armeabi-v7a
android.orientation = portrait
android.bootstrap = sdl2
android.logcat_filters = *:S python:D
android.allow_backup = True

#
# Buildozer
#
[buildozer]

log_level = 2
warn_on_root = 1
