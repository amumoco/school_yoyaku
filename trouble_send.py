import os
import config
from utils import get_current
from send_discord import send_discord_message

# 10 ~ 23時

def get_log_filename(sports):
    logs = []
    _, _, _, hour = get_current()
    hour_ago = hour - 1
    #file_path = f"/home/amumoco/log/cron_yoyaku_15.log"
    file_path = "/home/amumoco/log/{sports}/cron_yoyaku_{hour_format}.log"
    logs.append(file_path.format(sports=sports,hour_format=hour))
    logs.append(file_path.format(sports=sports,hour_format=hour_ago))
    return logs

def read_log(log_filename):
    log_name = os.path.abspath(log_filename)
    error_causes = [
            "HTTPConnectionPool", 
            "DevToolsActivePort",
            "element click intercepted"
            ]
    with open(log_filename, 'r', encoding='UTF-8') as f:
        for line in f:
            for error_cause in error_causes:
                if error_cause in line:
                    #body = f"@everyone\n【ERROR】{error_cause} → {log_name}"
                    body = f"【ERROR】{error_cause} → {log_name}"
                    send_discord_message(config.ERROR_NOTICE_WEBHOOK_URL, body, "")
                    return
    print("異常なし", log_name)


def main():  
    sports_list = ["basket","basket2","basket3", "volley","volley2",]
    for sports in sports_list:
        for log_filename in get_log_filename(sports):
            read_log(log_filename)

if __name__ == "__main__":
    main()
