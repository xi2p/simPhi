from PIL import Image, ImageFilter, ImageEnhance
import core
import scenes
import element
import tinytag
import os
import zipfile


def run():
    core.MODE = "autoplay"
    core.evalPainter = element.EvalPainter()

    core.scene = core.SELECT

    # ---------- GAME START ----------

    while 1:
        if core.scene == core.PLAYING or core.PAUSE:
            scenes.PlayingAuto.render()

        elif core.scene == core.END_1:
            scenes.End1.render()

        elif core.scene == core.END_2:
            scenes.End2.render()

        elif core.scene == core.PREPARE:
            scenes.Prepare.render()

        elif core.scene == core.SELECT:
            scenes.SelectBeatmap.render()

    core.send_to_server("shutdown")


if __name__ == '__main__':
    run()
    # if len(sys.argv) == 3:
    #     run(sys.argv[1], int(sys.argv[2]))
    # else:
    #     run(sys.argv[1], 0)
    # run("../downloaded_beatmap/Phigros Theme(offset=50ms).zip", 0)
