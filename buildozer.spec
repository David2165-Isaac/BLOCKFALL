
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

author = Violet Studios

android.accept_sdk_license = True

p4a.bootstrap = sdl2
p4a.branch = develop
p4a.api = 35
p4a.minapi = 24
p4a.ndk = 28c
p4a.build_tools_version = 35.0.0

android.api = 35
android.minapi = 24
android.ndk = 28c
android.build_tools_version = 35.0.0

android.archs = arm64-v8a,armeabi-v7a

android.sdk_path = /usr/local/lib/android/sdk

android.skip_update = True

android.allow_backup = True

android.orientation = portrait

android.logcat_filters = *:S python:D

[buildozer]

log_level = 2
warn_on_root = 1
