"""本機執行：下載今天的疊加規則，接在你的 NeverSink 過濾器最上方，存成「Jin-Daily.filter」。

用法：python apply_filter.py [基底過濾器檔名]
遊戲裡選一次「Jin-Daily」，之後每天更新只要在遊戲的過濾器選單重新選一次（或重登）就會套用。
"""
import os
import sys
import urllib.request

OVERLAY_URL = "https://cyl-jsl.github.io/poe2-daily/overlay.filter"
DEFAULT_BASE = "NeverSink's filter 2 - 1-REGULAR (no white).filter"
OUT_NAME = "Jin-Daily.filter"
MARK = "# Jin 每日行情疊加規則結束"


def filter_dir():
    import ctypes.wintypes
    buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
    ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)  # 5 = 我的文件（含 OneDrive 轉向）
    return os.path.join(buf.value, "My Games", "Path of Exile 2")


def main():
    base_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE
    d = filter_dir()
    base_path = os.path.join(d, base_name)
    if not os.path.exists(base_path):
        sys.exit(f"找不到基底過濾器：{base_path}")
    req = urllib.request.Request(OVERLAY_URL, headers={"User-Agent": "poe2-daily-apply/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        overlay = r.read().decode("utf-8").replace("\r\n", "\n")
    if MARK not in overlay or "Show #" not in overlay:
        sys.exit("下載的疊加規則不完整，這次不更新（保留舊的 Jin-Daily.filter）。")
    base = open(base_path, encoding="utf-8").read().replace("\r\n", "\n")
    header = (f"# Jin-Daily：每日行情疊加規則 + {base_name}\n"
              "# 由 poe2-daily/apply_filter.py 產生，請勿手動修改（會被覆蓋）。\n\n")
    out_path = os.path.join(d, OUT_NAME)
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(header + overlay + "\n" + base)
    os.replace(tmp, out_path)
    first = overlay.splitlines()[1] if len(overlay.splitlines()) > 1 else ""
    print(f"已更新：{out_path}\n{first.strip('# ')}")


if __name__ == "__main__":
    main()
