import calendar
from datetime import datetime

#---------------------------
# 現在時刻を返却
#---------------------------
def get_nowtime():
    start = datetime.now()
    return start.strftime("%Y-%m-%d %H:%M:%S.") + f"{int(start.microsecond / 1000):03d}"

#---------------------------
# 複数文字列を結合
#---------------------------
def args_to_str(*args):
    msg = ' '.join(str(arg) for arg in args)
    return msg

#---------------------------
# 複数文字列を結合
#---------------------------
def get_current():
    today = datetime.now()
    year = today.year
    month = int(today.strftime("%m"))  # 月を取得（1～12）
    day = int(today.strftime("%d"))  # 日を取得（1～31）
    hour = int(today.strftime("%H"))
    return year, month, day, hour

