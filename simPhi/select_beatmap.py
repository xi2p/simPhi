import pygame
import os
import core
import sys
import zipfile


RESOURCES_DIR = "../downloaded_beatmap"

if RESOURCES_DIR.endswith("/") or RESOURCES_DIR.endswith("\\"):
    RESOURCES_DIR = RESOURCES_DIR[:-1]

_zips = os.listdir(RESOURCES_DIR)
zips = []

for _zip in _zips:
    _zip = RESOURCES_DIR + os.sep + _zip
    if zipfile.is_zipfile(_zip):
        zips.append(_zip)

if zips:
    selected_zip = zips[0]
else:
    selected_zip = ''

screen = pygame.display.set_mode((core.WIDTH, core.HEIGHT))
surface = pygame.Surface((core.WIDTH, core.HEIGHT), pygame.SRCALPHA)


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            core.send_to_server("shutdown")
            sys.exit(0)

    if selected_zip:
        pass


