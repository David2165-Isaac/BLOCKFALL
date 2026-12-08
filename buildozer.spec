[app]

# App name
title = BLOCKFALL
package.name = blockfall
package.domain = org.blockfall

# Your main file
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,wav,json
source.exclude_exts = spec,yml,yaml,md

# Version
version = 0.1
version.regex = __version__ = ['"](.*)['"]
version.filename = %(source.dir)s/main.py

# What your app needs
requirements = python3,kivy

# Orientation - change if you want landscape
orientation = portrait

# Fullscreen?
fullscreen = 0

# Icon and Presplash - delete these 2 lines if you don't have the files
# icon.filename = %(source.dir)s/icon.png
# presplash.filename = %(source.dir)s/presplash.png

# Author
author = David
# If you have email, put it here
# contact = you@gmail.com

#
# Android specific
#

# THIS IS THE FIX - Accept license automatically
android.accept_sdk_license = True

# API levels - DO NOT use 38, use 36
android.api = 36
android.minapi = 24
android.sdk = 36
android.ndk = 28c
android.build_tools_version = 36.0.0

# Architecture - arm64 is for most modern phones
android.archs = arm64-v8a,armeabi-v7a

# Permissions - add only what you need
# android.permissions = INTERNET

# Keep the app in portrait/landscape as you set above
android.orientation = portrait

# Use SDL2 - best for Kivy games
android.bootstrap = sdl2

# Logcat - to see errors
android.logcat_filters = *:S python:D

# Allow backup
android.allow_backup = True

#
# Buildozer
#
[buildozer]

# Log level 2 = show everything
log_level = 2

# Don't warn
warn_on_root = 1
