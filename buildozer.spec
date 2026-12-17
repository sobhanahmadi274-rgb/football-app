[app]
title = Football App
package.name = footballapp
package.domain = com.sobhan
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
source.exclude_patterns = server.py,requirements.txt,Procfile,football.db,user_data.json,__pycache__,venv,.git,.github,buildozer.log,bin,.buildozer
version = 0.1
requirements = python3,kivy==2.2.1,kivymd==1.1.1,pillow,requests,urllib3
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.archs = arm64-v8a
android.api = 33
android.minapi = 21
android.ndk = 25b
android.build_tools_version = 33.0.2
android.accept_sdk_license = True
icon.filename = %(source.dir)s/images/icon.png

[buildozer]
log_level = 2
warn_on_root = 0
