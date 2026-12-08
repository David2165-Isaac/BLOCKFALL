[app]

title = BLOCKFALL
package.name = blockfall
package.domain = org.blockfall

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,wav,json
source.exclude_exts = spec,yml,yaml,md

version = 0.1

requirements = python3,kivy

orientation = portrait
fullscreen = 0

author = David

#
# Android specific
#

android.accept_sdk_license = True

# Use p4a. prefix for the new Buildozer
p4a.bootstrap = sdl2
p4a.api = 35
p4a.minapi = 24
p4a.ndk = 28c
p4a.build_tools_version = 35.0.0

# Keep old names too
android.api = 35
android.minapi = 24
android.ndk = 28c
android.build_tools_version = 35.0.0

android.archs = arm64-v8a,armeabi-v7a
android.orientation = portrait
android.logcat_filters = *:S python:D
android.allow_backup = True

#
# Buildozer
#
[buildozer]

log_level = 2
warn_on_root = 1
