
[app]

title = BLOCKFALL
package.name = blockfall
package.domain = org.violetstudios

source.dir = .
source.include_exts = py,png,jpg,jpeg,json,wav,kv
source.exclude_dirs = .git,.github,bin,.buildozer

version = 1.0.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.archs = arm64-v8a

android.permissions = VIBRATE

[buildozer]

log_level = 2
warn_on_root = 1
