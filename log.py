from utils import get_nowtime, args_to_str, get_current
from send_discord import send_discord_message

#---------------------------
# ログファイル名定義
#---------------------------
def get_log_file():
    _, _, _, hour = get_current()
    file_path = f"/home/amumoco/log/yoyaku_{hour}.log"
    return file_path

#---------------------------
# ログ出力部品
#---------------------------
def send_log(*args, webhook_url=None, title=None): 
    body = args_to_str(*args)
    if webhook_url:
        if not send_discord_message(webhook_url, body, title):
            print("Discord送信できませんでした", body)
    return body

#---------------------------
# ログ出力部品
#---------------------------
def base_log(level, *args, webhook_url=None, title=None):
    nowtime = get_nowtime()
    print(f"[{level}]", *args, f"({nowtime})")
    if webhook_url:
        body = args_to_str(*args)
        if not send_discord_message(webhook_url, body, title):
            print("Discord送信できませんでした", body)

#---------------------------
# ERRORログを出力
#---------------------------
def error(*args, webhook_url=None, title=None):
    base_log("ERROR", *args, webhook_url=webhook_url, title=title)

#---------------------------
# INFOログを出力
#---------------------------
def info(*args, webhook_url=None, title=None):
    base_log("INFO", *args, webhook_url=webhook_url, title=title)

#---------------------------
# FAILログを出力
#---------------------------
def fail(*args, webhook_url=None, title=None):
    base_log("FAIL", *args, webhook_url=webhook_url, title="【体育館予約失敗】")

#---------------------------
# DEBUGログを出力
#---------------------------
def debug(*args):
    base_log("DEBUG", *args)

