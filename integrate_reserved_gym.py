import os
from pathlib import Path

import config

_LOCK_DIR = Path(__file__).resolve().parent


def integrate_txt(sports):
    # パス設定（プロジェクト直下のロックファイル）
    LOCK_FILE = str(_LOCK_DIR / ".integrate_reserved_gym.lock")
    DEST_FILE = config.COM_RESERVED_TEXT
   
    reserved_txt = config.EACH_RESERVED_TEXT.format(sports=sports)
    # ① lockファイルがなければ処理続行
    if os.path.exists(LOCK_FILE):
        return

    try:
        # ② lockファイルを作成
        with open(LOCK_FILE, "w") as f:
            f.write("locked")
        
        # ③ srcファイルからdestファイルへ追加           
        with open(reserved_txt, "r", encoding="utf-8") as f:
            src_lines = [line.strip() for line in f if line.strip()]
            if src_lines:
            # 既存行を取得
                dest_lines = []
                if os.path.exists(DEST_FILE):    
                    with open(DEST_FILE, "r", encoding="utf-8") as f:   
                        dest_lines = [line.strip() for line in f]
        with open(DEST_FILE, "a", encoding="utf-8") as f:
            for line in src_lines:
                if line not in dest_lines:        
                    f.write(line + "\n")

        # ④ srcファイルを空にする
        open(reserved_txt, "w", encoding="utf-8").close()
    finally:
        # ⑤ lockファイルを削除
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)

#if __name__ == "__main__":
#integrate_txt("basket")
