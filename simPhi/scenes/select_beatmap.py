import pygame
import sys
import core
import data
import tinytag
from PIL import Image, ImageFilter, ImageEnhance
import os
from core import CONTINUE


class SelectBeatmap:
    def __init__(self):
        pass

    def render(self):

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                core.send_to_server("shutdown")
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                print(event.scancode)

                if event.scancode == 80:
                    core.surface.fill((128, 128, 128, 100))
                    core.surface.blit(core.select_wait_text, (core.WIDTH / 2 - core.select_wait_text.get_width() / 2,
                                                              core.HEIGHT / 2 - core.select_wait_text.get_height() / 2))
                    core.screen.blit(core.surface, (0, 0))
                    pygame.display.flip()

                    core.zip_index += 1
                    core.selected_zip = core.zips[core.zip_index % len(core.zips)]

                    core.archive = core.zipfile.ZipFile(core.selected_zip)

                    for file_name in core.archive.namelist():
                        if file_name.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                            core.archive.extract(file_name, "cache")

                            pil_blurred = Image.open(f"cache/{file_name}").convert("RGB").filter(
                                ImageFilter.GaussianBlur(radius=15))

                            bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                            pil_blurred = bright_enhancer.enhance(0.5)
                            # bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                            # img = bright_enhancer.enhance(0.5)
                            # pil_blurred.convert("RGB").save("./cache/shot.jpg")

                            core.background = pygame.transform.smoothscale(
                                pygame.image.fromstring(pil_blurred.tobytes(), pil_blurred.size, "RGB"),
                                (core.WIDTH, core.HEIGHT)
                            )
                            core.select_title = core.font30.render(
                                os.path.basename(core.selected_zip), True, (255, 255, 255),
                                (50, 50, 50, 100))
                            break
                elif event.scancode == 79:
                    core.surface.fill((128, 128, 128, 100))
                    core.surface.blit(core.select_wait_text, (core.WIDTH / 2 - core.select_wait_text.get_width() / 2,
                                                              core.HEIGHT / 2 - core.select_wait_text.get_height() / 2))
                    core.screen.blit(core.surface, (0, 0))
                    pygame.display.flip()
                    core.zip_index -= 1
                    core.selected_zip = core.zips[core.zip_index % len(core.zips)]

                    core.archive = core.zipfile.ZipFile(core.selected_zip)
                    for file_name in core.archive.namelist():
                        if file_name.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                            core.archive.extract(file_name, "cache")

                            pil_blurred = Image.open(f"cache/{file_name}").convert("RGB").filter(
                                ImageFilter.GaussianBlur(radius=15))

                            bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                            pil_blurred = bright_enhancer.enhance(0.5)
                            # bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                            # img = bright_enhancer.enhance(0.5)
                            # pil_blurred.convert("RGB").save("./cache/shot.jpg")

                            core.background = pygame.transform.smoothscale(
                                pygame.image.fromstring(pil_blurred.tobytes(), pil_blurred.size, "RGB"),
                                (core.WIDTH, core.HEIGHT)
                            )
                            core.select_title = core.font30.render(os.path.basename(core.selected_zip),
                                                                   True, (255, 255, 255), (50, 50, 50, 100))
                            break
                elif event.scancode == 40:
                    # enter
                    core.surface.fill((128, 128, 128, 100))
                    core.surface.blit(core.select_wait_text, (core.WIDTH / 2 - core.select_wait_text.get_width() / 2,
                                                              core.HEIGHT / 2 - core.select_wait_text.get_height() / 2))
                    core.screen.blit(core.surface, (0, 0))
                    pygame.display.flip()
                    data.load_beatmap(core.selected_zip)
                    core.name_text = core.font25.render("| " + core.NAME, True, (255, 255, 255))
                    core.level_text = core.font25.render(core.LEVEL, True, (255, 255, 255))
                    core.title_text = core.font40.render(core.NAME, True, (255, 255, 255))
                    # core.title_text = core.font40.render(core.NAME, True, (255, 255, 255))
                    pygame.mixer.music.load(core.SONG)
                    core.DURATION = tinytag.TinyTag.get(core.SONG).duration
                    core.beat = core.BeatObject.get_value((-core.OFFSET / 1000) / 60)

                    core.send_to_server(f"gc {core.beat}")
                    respond = core.read_server()[:-2]
                    respond = core.read_server()[:-2]
                    respond = core.read_server()[:-2]
                    respond = core.read_server()[:-2]
                    if core.MODE == "userplay":
                        respond = core.read_server()[:-2]
                    respond = core.read_server()[:-2]
                    respond = respond.split("|")
                    core.score, \
                        core.perfect_num, core.good_num, core.bad_num, core.miss_num, core.combo, core.max_combo = map(
                            int,
                            respond)
                    core.scene = core.PREPARE
                    return CONTINUE
                elif event.scancode == 82:
                    # up
                    if core.MODE == "autoplay":
                        core.MODE = "userplay"
                    else:
                        core.MODE = "autoplay"
                elif event.scancode == 81:
                    # down
                    if core.MODE == "autoplay":
                        core.MODE = "userplay"
                    else:
                        core.MODE = "autoplay"

            core.screen.fill((0, 0, 0))
            if core.background is not None:
                core.surface.blit(core.background, (0, 0))
                core.surface.blit(core.select_title, (20, core.HEIGHT - core.select_title.get_height() - 20))
            if core.MODE == "autoplay":
                pygame.draw.rect(core.surface, (100, 100, 100, 150), (20, 20, 160, 25))
                core.surface.blit(core.font20.render("AUTOPLAY", True, (255, 255, 255)), (20+80-50, 30-10))
                core.surface.blit(core.font20.render("YOURPLAY", True, (200, 200, 200)), (20+80-50, 30-10+25))
            else:
                pygame.draw.rect(core.surface, (100, 100, 100, 150), (20, 45, 160, 25))
                core.surface.blit(core.font20.render("AUTOPLAY", True, (200, 200, 200)), (20+80-50, 30-10))
                core.surface.blit(core.font20.render("YOURPLAY", True, (255, 255, 255)), (20+80-50, 30-10+25))
            core.screen.blit(core.surface, (0, 0))
            pygame.display.flip()
