"""找遊戲相關的本機路徑與資料（只在 Windows 上用）。"""
import os


def filter_dir():
    import ctypes.wintypes
    buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
    ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)  # 5 = 我的文件（含 OneDrive 轉向）
    return os.path.join(buf.value, "My Games", "Path of Exile 2")


def game_bases():
    """pob2 離線資料裡的遊戲基底清單（有裝 pob2 才有）。"""
    p = os.path.join(os.environ.get("LOCALAPPDATA", ""), "pob4agents2", "engine", "Data", "poe2", "zh-rTW", "items.json")
    try:
        import json
        return set(json.load(open(p, encoding="utf-8"))["entries"])
    except (OSError, ValueError, KeyError):
        return set()
