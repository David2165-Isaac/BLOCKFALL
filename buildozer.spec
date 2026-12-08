
[app]

title = BLOCKFALL
package.name = blockfall
package.domain = org.violetstudios

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf,mp3,wav,json
source.exclude_exts = spec,yml,yaml,md

version = 0.1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

author = Violet Studios

android.accept_sdk_license = True

android.api = 35
android.minapi = 24
android.ndk = 28c

android.archs = arm64-v8a

android.sdk_path = /home/runner/.android/sdk

android.skip_update = True

p4a.bootstrap = sdl2
p4a.branch = master

android.allow_backup = True
android.debug_artifact = apk

[buildozer]

log_level = 2
warn_on_root = 1
