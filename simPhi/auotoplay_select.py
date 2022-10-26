from PIL import Image, ImageFilter, ImageEnhance
import core
import pygame
import sys
import time
import data
import easing
import element
import tinytag
import typing as T
import os
import zipfile


def run():
    core.MODE = "autoplay"
    pygame.init()

    # ---------- PYGAME INIT ----------
    # 初始化音频
    pygame.mixer.init()
    # pygame.mixer.music.load(core.SONG)

    # 初始化图像
    # pil_blurred = Image.open(core.IMAGE).filter(ImageFilter.GaussianBlur(radius=25))
    # brightEnhancer = ImageEnhance.Brightness(pil_blurred)
    # img = brightEnhancer.enhance(0.5)
    # img.convert("RGB").save("./cache/bg_b_b.jpg", quality=75)
    # # convert it back to a pygame surface
    # background = pygame.transform.smoothscale(pygame.image.load("./cache/bg_b_b.jpg"),
    #                                           (core.WIDTH, core.HEIGHT))
    background: T.Union[pygame.Surface, None] = None

    # 初始化字体
    font40 = pygame.font.Font("./resources/cmdysj.ttf", 40)
    font30 = pygame.font.Font("./resources/cmdysj.ttf", 30)
    font25 = pygame.font.Font("./resources/cmdysj.ttf", 25)
    font20 = pygame.font.Font("./resources/cmdysj.ttf", 20)

    name_text = font25.render("| " + core.NAME, True, (255, 255, 255))
    level_text = font25.render(core.LEVEL, True, (255, 255, 255))
    copyright_text = font20.render("SimPhi Project - Code by xi2p", True, (200, 200, 200))

    # 初始化界面
    screen = pygame.display.set_mode((core.WIDTH, core.HEIGHT))
    surface = pygame.Surface((core.WIDTH, core.HEIGHT), pygame.SRCALPHA)
    pygame.display.set_caption("SimPhi v1.2.0 - Code by xi2p")
    pause_surface = pygame.Surface((core.WIDTH, core.HEIGHT), pygame.SRCALPHA)
    unpause_text = font30.render("Press Esc to unpause...", True, (200, 200, 200))

    # 初始化时钟
    clock = pygame.time.Clock()

    # ---------- PYGAME INIT ----------

    # ---------- GAME INIT ----------

    # beat = core.BeatObject.get_value(skip / 60)
    skip = 0
    beat = 0
    core.OFFSET -= 175
    note_num = 0
    duration = -1

    # elementPainter = element.ElementPainter()
    evalPainter = element.EvalPainter()

    if core.NOTE_NUM == 0:
        core.NOTE_NUM = 1
        note_num = 1

    # - - - Select Beatmap - - -
    if core.RESOURCES_DIR.endswith("/") or core.RESOURCES_DIR.endswith("\\"):
        core.RESOURCES_DIR = core.RESOURCES_DIR[:-1]

    _zips = os.listdir(core.RESOURCES_DIR)
    zips = []
    zip_index = 0

    for _zip in _zips:
        _zip = core.RESOURCES_DIR + os.sep + _zip
        if zipfile.is_zipfile(_zip):
            zips.append(_zip)

    if zips:
        selected_zip = zips[zip_index % len(zips)]
    else:
        selected_zip = ''

    # screen = pygame.display.set_mode((core.WIDTH, core.HEIGHT))
    # surface = pygame.Surface((core.WIDTH, core.HEIGHT), pygame.SRCALPHA)
    select_title: T.Union[pygame.Surface, None] = None
    select_wait_text = pygame.font.Font("resources/cmdysj.ttf", 50).render("加载中...", True, (255, 255, 255))

    archive = zipfile.ZipFile(selected_zip)
    for file_name in archive.namelist():
        if file_name.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
            archive.extract(file_name, "cache")
            # background = pygame.image.load(f"cache/{file_name}")

            pil_blurred = Image.open(f"cache/{file_name}").filter(ImageFilter.GaussianBlur(radius=15))
            # bright_enhancer = ImageEnhance.Brightness(pil_blurred)
            # img = bright_enhancer.enhance(0.5)
            # pil_blurred.convert("RGB").save("./cache/shot.jpg")

            background = pygame.transform.smoothscale(
                pygame.image.fromstring(pil_blurred.tobytes(), pil_blurred.size, "RGB"),
                (core.WIDTH, core.HEIGHT)
            )
            select_title = font30.render(os.path.basename(selected_zip), True, (255, 255, 255), (50, 50, 50, 100))
            break
            # # img = Image.f
            # background = pygame.image.frombuffer(archive.read(file_name), (100, 100), "RGB")

    # - - - Select Beatmap - - -

    # ---------- GAME INIT ----------

    # ---------- GAME SCENE ----------
    SELECT = -1
    PREPARE = 0
    PLAYING = 1
    END_1 = 2
    END_2 = 3
    scene = SELECT

    # ---------- GAME SCENE ----------

    # ---------- GAME START ----------

    start = -1

    # core.send_to_server(f"gc {beat}")
    # respond = core.read_server()[:-2]
    # respond = core.read_server()[:-2]
    # respond = core.read_server()[:-2]
    # # respond = core.read_server()[:-2]
    # respond = core.read_server()[:-2]
    # respond = core.read_server()[:-2]
    # respond = respond.split("|")
    # core.score, core.perfect_num, core.good_num, core.bad_num, core.miss_num, core.combo, core.max_combo = map(int,
    #                                                                                                            respond)

    # ---------- GAME START ----------

    while 1:
        if scene == PLAYING or core.PAUSE:
            # ---------- EVENT RESPOND ----------

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    core.send_to_server("shutdown")
                    sys.exit(0)
                elif event.type == pygame.MOUSEWHEEL:
                    core.OFFSET += event.y * 25
                elif event.type == pygame.KEYDOWN:
                    if event.scancode == 41:
                        # Esc
                        core.PAUSE = not core.PAUSE

                        if core.PAUSE:
                            pygame.mixer.music.pause()
                            # pygame.image.save(screen, "./cache/shot.jpg")

                            # pil_blurred = Image.open("./cache/shot.jpg").filter(ImageFilter.GaussianBlur(radius=15))
                            pil_blurred = Image.frombytes("RGB", screen.get_size(), pygame.image.tostring(
                                screen, "RGB"
                            )).filter(ImageFilter.GaussianBlur(radius=15))
                            # bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                            # img = bright_enhancer.enhance(0.5)
                            # pil_blurred.convert("RGB").save("./cache/shot.jpg")

                            pause_surface = pygame.image.fromstring(pil_blurred.tobytes(),
                                                                    screen.get_size(), "RGB")

                        else:
                            pygame.mixer.music.unpause()

            # ---------- EVENT RESPOND ----------

            # ---------- ESSENTIAL ----------
            if not pygame.mixer.music.get_busy() and not core.PAUSE:
                scene = END_1
                start = time.time()
                continue

            if beat < 0:
                beat = core.BeatObject.get_value((pygame.mixer.music.get_pos() / 1000 + skip - core.OFFSET / 1000) / 60)
                continue

            screen.blit(background, (0, 0))
            # screen.fill((50, 50, 50))
            surface.fill((0, 0, 0, 0))

            # 进度条
            pygame.draw.rect(screen, (200, 200, 200),
                             ((0, 0), ((pygame.mixer.music.get_pos() / 1000 + skip) / duration * core.WIDTH, 8)))

            # ---------- ESSENTIAL ----------

            # ---------- DISPLAY ELEMENTS ----------
            core.send_to_server(f"gc {beat}")
            respond = core.read_server()[:-2]
            # print(c.Fore.RED, respond)

            if respond:
                respond = respond.split("|")

                for block in respond:
                    x1, y1, x2, y2, alpha = map(float, block.split(" "))
                    pygame.draw.line(surface, (255, 255, 255, alpha), (x1, y1), (x2, y2), width=5)

            respond = core.read_server()[:-2]

            if respond:
                respond = respond.split("|")
                for block in respond:
                    # print(c.Fore.CYAN, block)
                    if block[0] != "4":
                        _, x1, y1, x2, y2, x3, y3, x4, y4, r, g, b, alpha = map(float, block.split(" "))
                        pygame.draw.polygon(surface,
                                            (r, g, b, alpha), [
                                                (x1, y1),
                                                (x2, y2),
                                                (x3, y3),
                                                (x4, y4),
                                            ])
                    elif block[0] == "4":
                        _, x1, y1, x2, y2, x3, y3, x4, y4, x5, x6, x7, x8, y5, y6, y7, y8, r, g, b, alpha = \
                            map(float, block.split(" "))

                        pygame.draw.polygon(surface,
                                            (r, g, b, alpha), [
                                                (x1, y1),
                                                (x2, y2),
                                                (x3, y3),
                                                (x4, y4),
                                            ])
                        pygame.draw.polygon(surface,
                                            (r, g, b, alpha), [
                                                (x5, y5),
                                                (x6, y6),
                                                (x7, y7),
                                                (x8, y8),
                                            ])

            respond = core.read_server()[:-2]
            # print(c.Fore.GREEN, respond)
            if respond:
                respond = respond.split("|")
                for block in respond:
                    x, y = map(float, block.split(' '))
                    evalPainter.add_note(x, y, core.Eval.PERFECT)

            respond = core.read_server()[:-2]
            # print(c.Fore.YELLOW, respond)
            if respond and core.ENABLE_SOUND:
                respond = respond.split("|")
                for block in respond:
                    _type = int(block)
                    if _type == element.Note.TAP:
                        core.TAP_SOUND.play()
                    elif _type == element.Note.DRAG:
                        core.DRAG_SOUND.play()
                    elif _type == element.Note.FLICK:
                        core.FLICK_SOUND.play()
                    else:
                        core.TAP_SOUND.play()
                    note_num += 1

            respond = core.read_server()[:-2]

            if respond:
                respond = respond.split("|")
                core.score, \
                core.perfect_num, core.good_num, core.bad_num, core.miss_num, \
                core.combo, core.max_combo = map(int, respond)

            evalPainter.blit(surface)

            # ---------- DISPLAY ELEMENTS ----------

            # ---------- DISPLAY TEXTS ----------

            combo_text = font30.render("COMBO", True, (255, 255, 255))
            combo_num_text = font40.render(str(core.combo), True, (255, 255, 255))
            score_text = font30.render(str(core.score).rjust(7, '0'), True, (255, 255, 255))
            fps_text = font25.render(str(int(clock.get_fps())).rjust(3, "0"), True, (255, 255, 255))
            offset_text = font20.render(f"OFFSET={core.OFFSET}", True, (255, 255, 255))

            if core.combo >= 3:
                surface.blit(combo_text, (core.WIDTH / 2 - combo_text.get_width() / 2, 40))
                surface.blit(combo_num_text, (core.WIDTH / 2 - combo_num_text.get_width() / 2, 0))

            surface.blit(score_text, (core.WIDTH - score_text.get_width(), 0))
            surface.blit(fps_text, (0, 0))
            surface.blit(offset_text, (0, fps_text.get_height()))

            surface.blit(name_text, (5,
                                     core.HEIGHT - name_text.get_height() - 5))

            surface.blit(level_text, (core.WIDTH - level_text.get_width() - 5,
                                      core.HEIGHT - level_text.get_height() - copyright_text.get_height() - 5))

            surface.blit(copyright_text, (core.WIDTH - copyright_text.get_width() - 5,
                                          core.HEIGHT - copyright_text.get_height() - 5))

            # ---------- DISPLAY TEXTS ----------

            # ---------- REFRESH ----------

            if core.PAUSE:

                # surface.blit(core.Texture[core.Texture.GRAY_BG], (0, 0))
                # print(core.Texture[core.Texture.GRAY_BG].get_width())
                screen.blit(pause_surface, (0, 0))
                screen.blit(unpause_text,
                            (core.WIDTH / 2 - unpause_text.get_width() / 2,
                             core.HEIGHT / 2 - unpause_text.get_height() / 2 - 10))
            else:
                screen.blit(surface, (0, 0))
            pygame.display.flip()
            clock.tick(120)
            # beat = core.BeatObject.get_value(skip/60)
            beat = core.BeatObject.get_value((pygame.mixer.music.get_pos() / 1000 + skip - core.OFFSET / 1000) / 60)

            # ---------- REFRESH ----------

        elif scene == PREPARE:

            # ---------- EVENT RESPOND ----------

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    core.send_to_server("shutdown")
                    sys.exit(0)

            # ---------- EVENT RESPOND ----------

            # ---------- ESSENTIAL ----------

            if time.time() - start > core.PREPARE_DURATION:
                scene = PLAYING
                surface.set_alpha(255)
                pygame.mixer.music.play()
                continue

            screen.blit(background, (0, 0))
            # screen.fill((50, 50, 50))
            surface.fill((0, 0, 0, 0))

            # 进度条
            pygame.draw.rect(surface, (200, 200, 200),
                             (
                                 (0,
                                  core.HEIGHT / 2 - 3),
                                 (
                                     (min(time.time() - start, 1)) * 8 / core.PREPARE_DURATION * core.WIDTH,
                                     6)
                             ))

            # ---------- ESSENTIAL ----------

            # ---------- DISPLAY TEXTS ----------
            passed = time.time() - start
            fade = 1
            if passed < fade:
                alpha = passed / fade * 255
            elif passed > core.PREPARE_DURATION - fade:
                alpha = (core.PREPARE_DURATION - passed) / fade * 255
            else:
                alpha = 255

            title_text = font40.render(core.NAME, True, (200, 200, 200))

            surface.blit(title_text, (core.WIDTH / 2 - title_text.get_width() / 2,
                                      core.HEIGHT / 2 - title_text.get_height() / 2 - 50))

            surface.blit(copyright_text, (core.WIDTH - copyright_text.get_width() - 5,
                                          core.HEIGHT - copyright_text.get_height() - 5))

            surface.set_alpha(alpha)

            # ---------- DISPLAY TEXTS ----------

            # ---------- REFRESH ----------

            screen.blit(surface, (0, 0))
            pygame.display.flip()
            clock.tick(120)

            # ---------- REFRESH ----------

        elif scene == END_1:

            # ---------- EVENT RESPOND ----------

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    core.send_to_server("shutdown")
                    sys.exit(0)

            # ---------- EVENT RESPOND ----------

            # ---------- ESSENTIAL ----------

            if time.time() - start > core.END_DURATION_1:
                scene = END_2
                background_clear = pygame.transform.smoothscale(pygame.image.load(core.IMAGE),
                                                                (core.WIDTH * 0.4, core.HEIGHT * 0.5))
                t2x = easing.code2FuncDict[4](0, core.END_DURATION_2, core.WIDTH / 2, 0)
                phi_image = pygame.image.load("./resources/texture/phi.png")
                score_text = font40.render("1000000", True, (255, 255, 255))
                max_combo_text = font20.render(f"ALL PERFECT", True, (240, 10, 100))

                perfect_text = font20.render("Perfect", True, (255, 255, 255))
                good_text = font20.render("Good", True, (255, 255, 255))
                bad_text = font20.render("Bad", True, (255, 255, 255))
                miss_text = font20.render("Miss", True, (255, 255, 255))

                perfect_num_text = font20.render(f"{core.combo}", True, (255, 255, 255))
                good_num_text = font20.render("0", True, (255, 255, 255))
                bad_num_text = font20.render("0", True, (255, 255, 255))
                miss_num_text = font20.render("0", True, (255, 255, 255))

                pygame.mixer.music.load("./resources/audio/GameOver.wav")
                pygame.mixer.music.play(-1, fade_ms=200)
                start = time.time()
                continue

            screen.blit(background, (0, 0))
            # screen.fill((50, 50, 50))
            surface.fill((0, 0, 0, 0))

            # ---------- ESSENTIAL ----------

            # ---------- DISPLAY TEXTS ----------

            passed = time.time() - start
            delta_y = 90 * passed / 1

            combo_text = font30.render("COMBO", True, (255, 255, 255))
            combo_num_text = font40.render(str(note_num), True, (255, 255, 255))
            score_text = font30.render(str(int(note_num / core.NOTE_NUM * 1000000)).rjust(7, '0'), True,
                                       (255, 255, 255))

            fps_text = font25.render(str(int(clock.get_fps())).rjust(3, "0"), True, (255, 255, 255))
            offset_text = font20.render(f"OFFSET={core.OFFSET}", True, (255, 255, 255))

            if note_num >= 3:
                surface.blit(combo_text, (core.WIDTH / 2 - combo_text.get_width() / 2, 40 - delta_y))
                surface.blit(combo_num_text, (core.WIDTH / 2 - combo_num_text.get_width() / 2, 0 - delta_y))

            surface.blit(score_text, (core.WIDTH - score_text.get_width(), 0 - delta_y))
            surface.blit(fps_text, (0, 0 - delta_y))
            surface.blit(offset_text, (0, fps_text.get_height() - delta_y))

            surface.blit(name_text, (5,
                                     core.HEIGHT - name_text.get_height() - 5 + delta_y))

            surface.blit(level_text, (core.WIDTH - level_text.get_width() - 5,
                                      core.HEIGHT - level_text.get_height() - copyright_text.get_height() - 5 + delta_y))

            surface.blit(copyright_text, (core.WIDTH - copyright_text.get_width() - 5,
                                          core.HEIGHT - copyright_text.get_height() - 5 + delta_y))

            # ---------- DISPLAY TEXTS ----------

            # ---------- REFRESH ----------

            screen.blit(surface, (0, 0))
            pygame.display.flip()
            clock.tick(120)

            # ---------- REFRESH ----------

        elif scene == END_2:

            # ---------- EVENT RESPOND ----------

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    core.send_to_server("shutdown")
                    sys.exit(0)
                if event.type == pygame.KEYDOWN:
                    if event.scancode == 40:
                        # Enter
                        start = -1
                        scene = SELECT

            # ---------- EVENT RESPOND ----------

            # ---------- ESSENTIAL ----------

            screen.blit(background, (0, 0))
            # screen.fill((50, 50, 50))
            surface.fill((0, 0, 0, 0))

            # ---------- ESSENTIAL ----------

            # ---------- DISPLAY ----------

            passed = time.time() - start
            if passed > core.END_DURATION_2:
                passed = core.END_DURATION_2

            delta_x = t2x.calculate(passed)

            # 左半边
            pygame.draw.rect(surface, (32, 32, 32, 225), (
                core.WIDTH * 0.05 - delta_x - 5, core.HEIGHT * 0.15 - 5,
                core.WIDTH * 0.4 + 10, core.HEIGHT * 0.5 + 10,
            ))
            surface.blit(background_clear, (core.WIDTH * 0.05 - delta_x, core.HEIGHT * 0.15))

            # 右半边
            pygame.draw.rect(surface, (32, 32, 32, 225), (
                core.WIDTH * 0.55 + delta_x - 5, core.HEIGHT * 0.15 - 5,
                core.WIDTH * 0.4 + 10, core.HEIGHT * 0.3 + 10,
            ))

            pygame.draw.rect(surface, (32, 32, 32, 225), (
                core.WIDTH * 0.55 + delta_x - 5, core.HEIGHT * 0.5 - 5,
                core.WIDTH * 0.4 + 10, core.HEIGHT * 0.15 + 10,
            ))

            surface.blit(phi_image, (
                core.WIDTH * 0.57 + delta_x - 5, core.HEIGHT * 0.3 - 5 - phi_image.get_height() / 2
            ))

            surface.blit(score_text, (
                core.WIDTH * 0.57 + delta_x + 8 + phi_image.get_width(),
                core.HEIGHT * 0.3 - 5 - score_text.get_height() / 2 - 10
            ))

            surface.blit(max_combo_text, (
                core.WIDTH * 0.57 + delta_x + 8 + phi_image.get_width(),
                core.HEIGHT * 0.3 - 5 - max_combo_text.get_height() / 2 + 25
            ))

            surface.blit(perfect_text, (
                core.WIDTH * 0.55 + delta_x - 5 - 10 + (core.WIDTH * 0.4 + 10) * 0.2 - perfect_text.get_width() / 2,
                core.HEIGHT * 0.545 - 5 - perfect_text.get_height() / 2
            ))

            surface.blit(good_text, (
                core.WIDTH * 0.55 + delta_x - 5 + (core.WIDTH * 0.4 + 10) * 0.4 - good_text.get_width() / 2,
                core.HEIGHT * 0.545 - 5 - good_text.get_height() / 2
            ))

            surface.blit(bad_text, (
                core.WIDTH * 0.55 + delta_x - 5 + (core.WIDTH * 0.4 + 10) * 0.6 - bad_text.get_width() / 2,
                core.HEIGHT * 0.545 - 5 - bad_text.get_height() / 2
            ))

            surface.blit(miss_text, (
                core.WIDTH * 0.55 + delta_x - 5 + (core.WIDTH * 0.4 + 10) * 0.8 - miss_text.get_width() / 2,
                core.HEIGHT * 0.545 - 5 - miss_text.get_height() / 2
            ))

            surface.blit(perfect_num_text, (
                core.WIDTH * 0.55 + delta_x - 5 - 10 + (core.WIDTH * 0.4 + 10) * 0.2 - perfect_num_text.get_width() / 2,
                core.HEIGHT * 0.615 - 5 - perfect_num_text.get_height() / 2
            ))

            surface.blit(good_num_text, (
                core.WIDTH * 0.55 + delta_x - 5 + (core.WIDTH * 0.4 + 10) * 0.4 - good_num_text.get_width() / 2,
                core.HEIGHT * 0.615 - 5 - good_num_text.get_height() / 2
            ))

            surface.blit(bad_num_text, (
                core.WIDTH * 0.55 + delta_x - 5 + (core.WIDTH * 0.4 + 10) * 0.6 - bad_num_text.get_width() / 2,
                core.HEIGHT * 0.615 - 5 - bad_num_text.get_height() / 2
            ))

            surface.blit(miss_num_text, (
                core.WIDTH * 0.55 + delta_x - 5 + (core.WIDTH * 0.4 + 10) * 0.8 - miss_num_text.get_width() / 2,
                core.HEIGHT * 0.615 - 5 - miss_num_text.get_height() / 2
            ))

            title_text = font30.render(core.NAME, True, (200, 200, 200))
            surface.blit(title_text, (
                core.WIDTH * 0.05 - delta_x, core.HEIGHT * 0.73
            ))

            level_text = font25.render(core.LEVEL, True, (200, 200, 200))
            surface.blit(level_text, (
                core.WIDTH * 0.05 - delta_x, core.HEIGHT * 0.73 + level_text.get_height() + 10
            ))

            surface.blit(copyright_text, (core.WIDTH - copyright_text.get_width() - 5,
                                          core.HEIGHT - copyright_text.get_height() - 5))

            surface.set_alpha(200)
            # ---------- DISPLAY ----------

            # ---------- REFRESH ----------

            screen.blit(surface, (0, 0))
            pygame.display.flip()
            clock.tick(120)

            # ---------- REFRESH ----------

        elif scene == SELECT:

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    core.send_to_server("shutdown")
                    sys.exit(0)
                if event.type == pygame.KEYDOWN:
                    print(event.scancode)
                    if event.scancode == 80:
                        surface.fill((128, 128, 128, 100))
                        surface.blit(select_wait_text, (core.WIDTH / 2 - select_wait_text.get_width() / 2,
                                                        core.HEIGHT / 2 - select_wait_text.get_height() / 2))
                        screen.blit(surface, (0, 0))
                        pygame.display.flip()

                        zip_index += 1
                        selected_zip = zips[zip_index % len(zips)]

                        archive = zipfile.ZipFile(selected_zip)

                        for file_name in archive.namelist():
                            if file_name.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                                archive.extract(file_name, "cache")

                                pil_blurred = Image.open(f"cache/{file_name}").convert("RGB").filter(
                                    ImageFilter.GaussianBlur(radius=15))

                                bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                                pil_blurred = bright_enhancer.enhance(0.5)
                                # bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                                # img = bright_enhancer.enhance(0.5)
                                # pil_blurred.convert("RGB").save("./cache/shot.jpg")

                                background = pygame.transform.smoothscale(
                                    pygame.image.fromstring(pil_blurred.tobytes(), pil_blurred.size, "RGB"),
                                    (core.WIDTH, core.HEIGHT)
                                )
                                select_title = font30.render(os.path.basename(selected_zip), True, (255, 255, 255),
                                                             (50, 50, 50, 100))
                                break
                    elif event.scancode == 79:
                        surface.fill((128, 128, 128, 100))
                        surface.blit(select_wait_text, (core.WIDTH / 2 - select_wait_text.get_width() / 2,
                                                        core.HEIGHT / 2 - select_wait_text.get_height() / 2))
                        screen.blit(surface, (0, 0))
                        pygame.display.flip()
                        zip_index -= 1
                        selected_zip = zips[zip_index % len(zips)]

                        archive = zipfile.ZipFile(selected_zip)
                        for file_name in archive.namelist():
                            if file_name.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                                archive.extract(file_name, "cache")

                                pil_blurred = Image.open(f"cache/{file_name}").convert("RGB").filter(
                                    ImageFilter.GaussianBlur(radius=15))

                                bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                                pil_blurred = bright_enhancer.enhance(0.5)
                                # bright_enhancer = ImageEnhance.Brightness(pil_blurred)
                                # img = bright_enhancer.enhance(0.5)
                                # pil_blurred.convert("RGB").save("./cache/shot.jpg")

                                background = pygame.transform.smoothscale(
                                    pygame.image.fromstring(pil_blurred.tobytes(), pil_blurred.size, "RGB"),
                                    (core.WIDTH, core.HEIGHT)
                                )
                                select_title = font30.render(os.path.basename(selected_zip), True, (255, 255, 255),
                                                             (50, 50, 50, 100))
                                break
                    elif event.scancode == 40:
                        # enter
                        surface.fill((128, 128, 128, 100))
                        surface.blit(select_wait_text, (core.WIDTH / 2 - select_wait_text.get_width() / 2,
                                                        core.HEIGHT / 2 - select_wait_text.get_height() / 2))
                        screen.blit(surface, (0, 0))
                        pygame.display.flip()
                        data.load_beatmap(selected_zip)
                        name_text = font25.render("| " + core.NAME, True, (255, 255, 255))
                        level_text = font25.render(core.LEVEL, True, (255, 255, 255))
                        pygame.mixer.music.load(core.SONG)
                        core.DURATION = tinytag.TinyTag.get(core.SONG).duration
                        beat = core.BeatObject.get_value((skip - core.OFFSET / 1000) / 60)
                        start = time.time()

                        core.send_to_server(f"gc {beat}")
                        respond = core.read_server()[:-2]
                        respond = core.read_server()[:-2]
                        respond = core.read_server()[:-2]
                        # respond = core.read_server()[:-2]
                        respond = core.read_server()[:-2]
                        respond = core.read_server()[:-2]
                        respond = respond.split("|")
                        core.score, core.perfect_num, core.good_num, core.bad_num, core.miss_num, core.combo, core.max_combo = map(int,
                                                                                                           respond)
                        scene = PREPARE

                screen.fill((0, 0, 0))
                if background is not None:
                    surface.blit(background, (0, 0))
                    surface.blit(select_title, (20, core.HEIGHT - select_title.get_height() - 20))
                    screen.blit(surface, (0, 0))
                pygame.display.flip()

    core.send_to_server("shutdown")


if __name__ == '__main__':
    run()
    # if len(sys.argv) == 3:
    #     run(sys.argv[1], int(sys.argv[2]))
    # else:
    #     run(sys.argv[1], 0)
    # run("../downloaded_beatmap/Phigros Theme(offset=50ms).zip", 0)
