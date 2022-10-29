import csv
import gc
import json.decoder
import shutil
import core
import alterobj
import element
import os
from json import load
import zipfile

import mc2phi.main
import pec2rpe
import hashlib
import json2rpe


def list2beat(_list):
    return _list[0] + _list[1] / _list[2]


def load_rpe(rpe_path):
    backslash = "\\"
    # core.send_to_server(f"init {os.path.realpath('resources/audio/tap.wav').replace(backslash, '/')} "
    #                     f"{os.path.realpath('resources/audio/drag.wav').replace(backslash, '/')} "
    #                     f"{os.path.realpath('resources/audio/flick.wav').replace(backslash, '/')}")

    fp = open(rpe_path, 'r', encoding="UTF-8")
    chart_json = load(fp)
    fp.close()

    note_num = 0

    # 加载基本信息
    core.DURATION = 999
    core.NAME = chart_json["META"]["name"]
    core.ARTIST = chart_json["META"]["composer"]
    core.CHART = chart_json["META"]["charter"]
    core.LEVEL = chart_json["META"]["level"]
    core.IMAGE = chart_json["META"]["background"]
    core.SONG = chart_json["META"]["song"]
    core.OFFSET = chart_json["META"]["offset"]

    # 加载 秒拍转换
    core.BeatObject = alterobj.BeatObject(
        chart_json["BPMList"]
    )

    bpm = chart_json['BPMList'][0]['bpm']

    core.send_to_server(f"init {core.MODE} {bpm} {core.KEYBOARD_OFFSET / 1000 * bpm / 60}")

    x_scale = core.NOTE_X_SCALE

    type2id = {2: 4, 1: 1, 3: 3, 4: 2}
    print("reading and sending data to server ... ", end='')
    for judgeline_data in chart_json["judgeLineList"]:
        core.send_to_server("cj")

        alterobj.LineXObject(judgeline_data["eventLayers"][0]["moveXEvents"])
        alterobj.LineYObject(judgeline_data["eventLayers"][0]["moveYEvents"])
        alterobj.AngleObject(judgeline_data['eventLayers'][0]['rotateEvents'])
        alterobj.AlphaObject(judgeline_data['eventLayers'][0]['alphaEvents'])
        alterobj.NoteYObject(judgeline_data['eventLayers'][0]['speedEvents'])

        if judgeline_data.get("notes", False):
            for note_data in judgeline_data["notes"]:
                if not note_data["isFake"]:
                    note_num += 1
                # 2 -> Hold     1 -> Tap        3 -> Flick      4 -> Drag
                note_string = f"{type2id[note_data['type']]}" \
                              f" {note_data['positionX'] * x_scale}" \
                              f" {1 if (True if note_data['above'] == 1 else False) else 0}" \
                              f" {note_data['alpha']}" \
                              f" {list2beat(note_data['startTime'])}" \
                              f" {list2beat(note_data['endTime'])}" \
                              f" {1 if (True if note_data['isFake'] else False) else 0}" \
                              f" {note_data['speed']}"

                core.send_to_server("an " + note_string)

    core.NOTE_NUM = note_num

    gc.collect()
    print('done')


def is_rpe(rpe_path):
    try:
        fp = open(rpe_path, 'r', encoding="UTF-8")
        chart_json = load(fp)
        fp.close()

        # 检查基本信息
        _ = chart_json["META"]["name"]
        _ = chart_json["META"]["composer"]
        _ = chart_json["META"]["charter"]
        _ = chart_json["META"]["level"]
        _ = chart_json["META"]["background"]
        _ = chart_json["META"]["song"]
        _ = chart_json["META"]["offset"]

        # 加载 秒拍转换
        _ = alterobj.BeatObject(
            chart_json["BPMList"]
        )

        _ = chart_json['BPMList'][0]['bpm']

        # 检查一下文件头就差不多了吧
        return True
    except:
        return False


def is_pec(pec_path):
    pec_file = open(pec_path, "r", encoding="UTF-8")
    line = pec_file.readline().strip()
    pec_file.close()

    return line.isdigit()


def is_pigeon(json_path):
    try:
        a = json_path

        file_json = open(a, "r", encoding="utf-8")
        file_json = json.load(file_json)

        # 写入bpm
        _ = {"bpm": file_json["judgeLineList"][0]["bpm"], "startTime": [0, 0, 1]}
        # 遍历
        count = 0
        for judgeline in file_json["judgeLineList"][:3]:
            # 判定线不透明度
            _ = judgeline["judgeLineDisappearEvents"]
            _ = judgeline["judgeLineMoveEvents"]
            _ = judgeline["judgeLineRotateEvents"]
            _ = judgeline["speedEvents"]
            _ = judgeline["notesAbove"]
            _ = judgeline["notesBelow"]
        return True
    except:
        return False


def is_mc(mc_path):
    try:
        with open(mc_path, "r") as f:
            mc = json.load(f)

        _ = {
                "charter": mc["meta"]["creator"],
                "composer": mc["meta"]["song"]["artist"],
                "id": f"m.{mc['meta']['id']}",
                "level": mc["meta"]["version"],
                "name": mc["meta"]["song"]["title"],
                "offset": -mc["note"][-1]["offset"],
            }

        _ = mc["meta"]["mode_ext"]["column"]

        # 检查一下文件头就好

        return True
    except:
        return False
    

def load_dir(dir_path):
    if not os.path.exists("./cache/temp"):
        os.mkdir("./cache/temp")

    # 先压缩，并获取md5
    if os.path.exists("./cache/temp.zip"):
        os.remove("./cache/temp.zip")

    with zipfile.ZipFile("./cache/temp.zip", 'w', zipfile.ZIP_STORED) as temp_zip:
        files = os.listdir(dir_path)
        for file in files:
            temp_zip.write(dir_path + ("" if dir_path[-1] in ['\\', '/'] else "/") + file, arcname=file)

    load_zip("./cache/temp.zip")


def load_zip(zip_dir):
    print(f"loading file: {zip_dir}")
    if not zipfile.is_zipfile(zip_dir):
        print("Not a zip file!")
        raise zipfile.BadZipFile(
            "Not a zip file!"
        )
    print(f"checking zip md5 ...    ", end="")
    # 先验证md5
    file_object = open(zip_dir, 'rb')
    file_content = file_object.read()
    file_object.close()
    file_md5 = hashlib.md5(file_content)
    md5 = file_md5.hexdigest()
    print(md5)

    if os.path.exists(f"./cache/{md5}") and not core.NO_CACHE:
        print("cache found")
        print("loading cache ...    ", end='')
        load_rpe(f"./cache/{md5}/chart.json")

        core.SONG = f"./cache/{md5}/{core.SONG}"
        core.IMAGE = f"./cache/{md5}/{core.IMAGE}"
        print("done")

        return 0

    print("no cache found or in NO_CACHE_MODE")
    if os.path.exists("./cache/temp"):
        shutil.rmtree("./cache/temp")

    if os.path.exists(f"./cache/{md5}"):
        shutil.rmtree(f"./cache/{md5}")

    os.makedirs("./cache/temp")

    print("extracting zip files ...    ", end='')
    with zipfile.ZipFile(zip_dir, mode="r") as temp_zip:
        temp_zip.extractall("./cache/temp")
    print("done")

    print("reading files ...    ", end='')

    # 读取 info, 获取铺面文件路径
    chart = ''
    song = ''
    picture = ''
    level = "Unknown. ?"
    name = ''

    if os.path.exists("./cache/temp/info.txt"):
        try:
            with open("./cache/temp/info.txt", "r", encoding="gbk") as f:
                # 第一行是 #
                f.readline()
                line = f.readline()
                while line:
                    key, value = line.strip().split(": ")
                    if key == "Chart":
                        chart = value
                    elif key == "Picture":
                        picture = value
                    elif key == "Song":
                        song = value
                    elif key == "Name":
                        name = value
                    elif key == "Level":
                        level = value
                    line = f.readline()
        except UnicodeDecodeError:
            with open("./cache/temp/info.txt", "r", encoding="utf-8") as f:
                # 第一行是 #
                f.readline()
                line = f.readline()
                while line:
                    key, value = line.strip().split(": ")
                    if key == "Chart":
                        chart = value
                    elif key == "Picture":
                        picture = value
                    elif key == "Song":
                        song = value
                    elif key == "Name":
                        name = value
                    elif key == "Level":
                        level = value
                    line = f.readline()

    elif os.path.exists("./cache/temp/info.csv"):
        try:
            with open("./cache/temp/info.csv", "r", encoding="gbk") as f:
                csv_ptr = csv.reader(f)
                next(csv_ptr)
                values = next(csv_ptr)
                try:
                    values = next(csv_ptr)
                except StopIteration:
                    # 只有两行数据
                    pass
                chart = values[0]
                song = values[1]
                picture = values[2]
                name = values[6]
                level = values[7]
        except UnicodeDecodeError:
            with open("./cache/temp/info.csv", "r", encoding="utf-8") as f:
                csv_ptr = csv.reader(f)
                next(csv_ptr)
                values = next(csv_ptr)
                try:
                    values = next(csv_ptr)
                except StopIteration:
                    # 只有两行数据
                    pass
                chart = values[0]
                song = values[1]
                picture = values[2]
                name = values[6]
                level = values[7]

    if not picture:
        for file in os.listdir("./cache/temp"):
            if file.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                picture = file

    if not name:
        for file in os.listdir("./cache/temp"):
            if file.split(".")[-1].lower() in ["json", "pec", "mc"]:
                chart = file
                name = '.'.join(file.split(".")[:-1])

    if not song:
        for file in os.listdir("./cache/temp"):
            if file.split(".")[-1].lower() in ["mp3", "ogg", "wav", "aac"]:
                song = file

    print("done")

    print("copying files ...    ", end='')
    print("audio:", song)
    try:
        os.mkdir(f"./cache/{md5}")

        try:
            shutil.copy(f"./cache/temp/{song}", f"./cache/{md5}")
            shutil.copy(f"./cache/temp/{picture}", f"./cache/{md5}")
        except FileNotFoundError:
            print("error")
            # 有可能是解码异常
            # 用万能找文件法再找一次
            for file in os.listdir("./cache/temp"):
                if file.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                    picture = file
                elif file.split(".")[-1].lower() in ["json", "pec", "mc"]:
                    chart = file
                    name = '.'.join(file.split(".")[:-1])
                elif file.split(".")[-1].lower() in ["mp3", "ogg", "wav", "aac"]:
                    song = file
                    print("audio:", song)

            shutil.copy(f"./cache/temp/{song}", f"./cache/{md5}")
            shutil.copy(f"./cache/temp/{picture}", f"./cache/{md5}")

        print("done")

        print("decoding chart file ...    ", end='')

        try:
            # 尝试用三种格式去加载
            load_rpe(f"./cache/temp/{chart}")
            print("RPE FORMAT DETECTED")

            # rpe 解析成功
            shutil.copy(f"./cache/temp/{chart}", f"./cache/{md5}/chart.json")

        except:
            # 不是rpe格式
            try:
                pec2rpe.convert(f"./cache/temp/{chart}", "./cache/chart.json")
                print("PEC FORMAT DETECTED")
                # pec 解析成功

                shutil.copy("./cache/chart.json", f"./cache/{md5}/chart.json")

                # 补全信息
                with open(f"./cache/{md5}/chart.json", "r", encoding="utf-8") as f:
                    chart_json = json.load(f)

                chart_json["META"]["level"] = level
                chart_json["META"]["song"] = song
                chart_json["META"]["background"] = picture
                chart_json["META"]["name"] = name

                with open(f"./cache/{md5}/chart.json", "w", encoding="utf-8") as f:
                    json.dump(chart_json, f)

                load_rpe(f"./cache/{md5}/chart.json")

            except:
                try:
                    json2rpe.convert(f"./cache/temp/{chart}", "./cache/chart.json")
                    print("JSON FORMAT DETECTED")
                    # 官铺 json 解析成功

                    shutil.copy("./cache/chart.json", f"./cache/{md5}/chart.json")

                    # 补全信息
                    with open(f"./cache/{md5}/chart.json", "r", encoding="utf-8") as f:
                        chart_json = json.load(f)

                    chart_json["META"]["level"] = level
                    chart_json["META"]["song"] = song
                    chart_json["META"]["background"] = picture
                    chart_json["META"]["name"] = name

                    with open(f"./cache/{md5}/chart.json", "w", encoding="utf-8") as f:
                        json.dump(chart_json, f)

                    load_rpe(f"./cache/{md5}/chart.json")
                except:
                    try:
                        shutil.copy(f"./cache/temp/{chart}", f"./cache/{md5}")
                        mc2phi.main.convert(f"./cache/{md5}")
                        shutil.copy("./cache/m2pCache/chart.json", f"./cache/{md5}")
                        # os.remove(f"./cache/temp/{chart}")
                        load_rpe("./cache/m2pCache/chart.json")
                    except:
                        raise ValueError(
                            "Unsupported chart format."
                        )

        core.SONG = f"./cache/{md5}/{song}"
        core.IMAGE = f"./cache/{md5}/{picture}"
        print("done")
        return 0

    except Exception as e:
        shutil.rmtree(f"./cache/{md5}")
        raise e


def load_beatmap(path):
    if os.path.isdir(path):
        load_dir(path)
    else:
        try:
            load_zip(path)
        except zipfile.BadZipFile:
            mc2phi.main.convert(path)
            print("MC FORMAT DETECTED")
            load_beatmap("./cache/m2pCache")


def import_beatmap(path):
    if os.path.isdir(path):
        load_dir(path)
    else:
        try:
            load_zip(path)
        except zipfile.BadZipFile:
            mc2phi.main.convert(path)
            print("MC FORMAT DETECTED")
            import_beatmap("./cache/m2pCache")


def import_zip(zip_dir):
    print(f"importing file: {zip_dir}")
    if not zipfile.is_zipfile(zip_dir):
        print("Not a zip file!")
        raise zipfile.BadZipFile(
            "Not a zip file!"
        )
    print(f"checking zip md5 ...    ", end="")
    # 先验证md5
    file_object = open(zip_dir, 'rb')
    file_content = file_object.read()
    file_object.close()
    file_md5 = hashlib.md5(file_content)
    md5 = file_md5.hexdigest()
    # print(md5)

    if os.path.exists(f"./cache/{md5}"):
        shutil.rmtree(f"./cache/{md5}")

    if os.path.exists("./cache/temp"):
        shutil.rmtree("./cache/temp")

    os.makedirs("./cache/temp")

    print("extracting zip files ...    ", end='')
    with zipfile.ZipFile(zip_dir, mode="r") as temp_zip:
        temp_zip.extractall("./cache/temp")
    print("done")

    print("reading files ...    ", end='')

    # 读取 info, 获取铺面文件路径
    chart = ''
    song = ''
    picture = ''
    level = "Unknown. ?"
    name = ''

    if os.path.exists("./cache/temp/info.txt"):
        try:
            with open("./cache/temp/info.txt", "r", encoding="gbk") as f:
                # 第一行是 #
                f.readline()
                line = f.readline()
                while line:
                    key, value = line.strip().split(": ")
                    if key == "Chart":
                        chart = value
                    elif key == "Picture":
                        picture = value
                    elif key == "Song":
                        song = value
                    elif key == "Name":
                        name = value
                    elif key == "Level":
                        level = value
                    line = f.readline()
        except UnicodeDecodeError:
            with open("./cache/temp/info.txt", "r", encoding="utf-8") as f:
                # 第一行是 #
                f.readline()
                line = f.readline()
                while line:
                    key, value = line.strip().split(": ")
                    if key == "Chart":
                        chart = value
                    elif key == "Picture":
                        picture = value
                    elif key == "Song":
                        song = value
                    elif key == "Name":
                        name = value
                    elif key == "Level":
                        level = value
                    line = f.readline()

    elif os.path.exists("./cache/temp/info.csv"):
        try:
            with open("./cache/temp/info.csv", "r", encoding="gbk") as f:
                csv_ptr = csv.reader(f)
                next(csv_ptr)
                values = next(csv_ptr)
                try:
                    values = next(csv_ptr)
                except StopIteration:
                    # 只有两行数据
                    pass
                chart = values[0]
                song = values[1]
                picture = values[2]
                name = values[6]
                level = values[7]
        except UnicodeDecodeError:
            with open("./cache/temp/info.csv", "r", encoding="utf-8") as f:
                csv_ptr = csv.reader(f)
                next(csv_ptr)
                values = next(csv_ptr)
                try:
                    values = next(csv_ptr)
                except StopIteration:
                    # 只有两行数据
                    pass
                chart = values[0]
                song = values[1]
                picture = values[2]
                name = values[6]
                level = values[7]

    if not picture:
        for file in os.listdir("./cache/temp"):
            if file.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                picture = file


    print("done")

    print("copying files ...    ", end='')
    print("audio:", song)
    try:
        os.mkdir(f"./beatmaps/{md5}")

        try:
            shutil.copy(f"./cache/temp/{song}", f"./beatmaps/{md5}")
            shutil.copy(f"./cache/temp/{picture}", f"./beatmaps/{md5}")
        except FileNotFoundError:
            print("error")
            # 有可能是解码异常
            # 用万能找文件法再找一次
            for file in os.listdir("./cache/temp"):
                if file.split(".")[-1].lower() in ["jpg", "jpeg", "png", "bmp"]:
                    picture = file
                elif file.split(".")[-1].lower() in ["json", "pec", "mc"]:
                    chart = file
                    name = '.'.join(file.split(".")[:-1])
                elif file.split(".")[-1].lower() in ["mp3", "ogg", "wav", "aac"]:
                    song = file
                    print("audio:", song)

            shutil.copy(f"./cache/temp/{song}", f"./beatmaps/{md5}")
            shutil.copy(f"./cache/temp/{picture}", f"./beatmaps/{md5}")

        print("done")

        print("decoding chart file ...    ", end='')

        try:
            # 尝试用三种格式去加载
            load_rpe(f"./cache/temp/{chart}")
            print("RPE FORMAT DETECTED")

            # rpe 解析成功
            shutil.copy(f"./cache/temp/{chart}", f"./beatmaps/{md5}/chart.json")

        except:
            # 不是rpe格式
            try:
                pec2rpe.convert(f"./cache/temp/{chart}", "./cache/chart.json")
                print("PEC FORMAT DETECTED")
                # pec 解析成功

                shutil.copy("./cache/chart.json", f"./beatmaps/{md5}/chart.json")

                # 补全信息
                with open(f"./beatmaps/{md5}/chart.json", "r", encoding="utf-8") as f:
                    chart_json = json.load(f)

                chart_json["META"]["level"] = level
                chart_json["META"]["song"] = song
                chart_json["META"]["background"] = picture
                chart_json["META"]["name"] = name

                with open(f"./beatmaps/{md5}/chart.json", "w", encoding="utf-8") as f:
                    json.dump(chart_json, f)

                load_rpe(f"./beatmaps/{md5}/chart.json")

            except:
                try:
                    json2rpe.convert(f"./cache/temp/{chart}", "./cache/chart.json")
                    print("JSON FORMAT DETECTED")
                    # 官铺 json 解析成功

                    shutil.copy("./cache/chart.json", f"./beatmaps/{md5}/chart.json")

                    # 补全信息
                    with open(f"./beatmaps/{md5}/chart.json", "r", encoding="utf-8") as f:
                        chart_json = json.load(f)

                    chart_json["META"]["level"] = level
                    chart_json["META"]["song"] = song
                    chart_json["META"]["background"] = picture
                    chart_json["META"]["name"] = name

                    with open(f"./beatmaps/{md5}/chart.json", "w", encoding="utf-8") as f:
                        json.dump(chart_json, f)

                    load_rpe(f"./beatmaps/{md5}/chart.json")
                except:
                    try:
                        shutil.copy(f"./cache/temp/{chart}", f"./beatmaps/{md5}")
                        mc2phi.main.convert(f"./beatmaps/{md5}")
                        shutil.copy("./cache/m2pCache/chart.json", f"./beatmaps/{md5}")
                        # os.remove(f"./cache/temp/{chart}")
                        load_rpe("./cache/m2pCache/chart.json")
                    except:
                        raise ValueError(
                            "Unsupported chart format."
                        )

        print("done")
        return 0

    except Exception as e:
        shutil.rmtree(f"./beatmaps/{md5}")
        raise e

if __name__ == '__main__':
    # load_dir("resources/56769032")
    pec2rpe.convert("./resources/56769032/56769032.json", "dfksj")
