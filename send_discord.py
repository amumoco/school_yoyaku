import requests
from utils import get_nowtime

#---------------------------
# Discordにメッセージを送信
#---------------------------
def base_send_discord(webhook_url, content):
    data = {
        "content": content
    }
    try:
        response = requests.post(webhook_url, json=data)
        if response.status_code == 204:
            return True
        else:
            return False
    except Exception as e:
        print(e)
        return False

#---------------------------
# Discordにメッセージを送信
#---------------------------
def send_discord_message(webhook_url, body, title):
    current_time = get_nowtime()
    content = f"{body} [{current_time}]"
    if title:
        content = f"{title} [{current_time}] \n{body}"
    return base_send_discord(webhook_url, content)
