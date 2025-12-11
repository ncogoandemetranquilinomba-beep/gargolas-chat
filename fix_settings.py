
import os

# Append to settings.py
with open('delasgargolas/settings.py', 'a') as f:
    f.write("\nASGI_APPLICATION = 'delasgargolas.asgi.application'\n")
    f.write("CHANNEL_LAYERS = {'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}}\n")

print("Settings updated.")
