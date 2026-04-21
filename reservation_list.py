import time
from datetime import datetime
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

import constants
import send_discord
from log import info, error
from x_component import (
    harp_chromium_page,
    goto_resilient,
    login,
    base_click_text_button,
)


def webhook():
    return "https://discord.com/api/webhooks/1375060899458580520/Y0OqBsQzeelrRdxH0Ww9dQBRRjyYlkKL-miLueYTc2tbKiCtX7rr18d73amKzi3CUhFK"


def logout(page):
    base_click_text_button(page, "ログアウト", wait_time=1)


def filter(page):
    datetime_list = []
    school_name_list = []

    url = "https://yoyaku.harp.lg.jp/sapporo/RequestStatuses/Index?t=1&p=1&s=20"
    goto_resilient(page, url)

    time.sleep(2)
    dialog = page.locator(
        'xpath=//button[@class="is-selectbox h-wFull v-btn v-btn--is-elevated v-btn--has-bg theme--light v-size--default"]'
    ).first
    dialog.click(force=True)
    honyoyaku = page.locator('xpath=//div[contains(text(),"本予約")]').first
    honyoyaku.click(force=True)
    time.sleep(2)

    try:
        list_root = page.locator('xpath=//div[@role="listitem"]')
        list_root.first.wait_for(timeout=10_000)
        yoyaku_datetimes = page.locator(
            'xpath=//div[@class="v-list-item__subtitle body-1"]'
        )
        for i in range(yoyaku_datetimes.count()):
            yd = yoyaku_datetimes.nth(i)
            yoyaku_date = yd.locator("time").inner_text()
            yoyaku_time = yd.locator("span.InputContainer").inner_text()
            datetime_list.append(yoyaku_date + yoyaku_time)
        schools = page.locator('xpath=//div[@class="v-list-item__title headline mb-1"]')
        for i in range(schools.count()):
            school_name_list.append(schools.nth(i).inner_text())
    except PlaywrightTimeoutError:
        info("予約なし")
    return datetime_list, school_name_list


def list(page, id, name):
    title = f"==========================================\n【ID: {id}  団体名: {name} 】"
    body_list = []
    datetime_list, school_name_list = filter(page)
    for date_time, school in zip(datetime_list, school_name_list):
        data = f"{date_time} {school} "
        date_str = data.split("(")[0]
        data_date = datetime.strptime(date_str, "%Y/%m/%d").date()
        today = datetime.now().date()
        if data_date > today:
            replace_data1 = data.replace("学校", "")
            replace_data2 = replace_data1.replace("/体育館", "")
            info(replace_data2)
            body_list.append(f"・{replace_data2} \n")

    sorted_data = sorted(
        body_list,
        key=lambda x: datetime.strptime(x.split("(")[0].lstrip("・"), "%Y/%m/%d"),
    )
    body = "\n".join(sorted_data)
    content = f"{title}\n{body}"
    send_discord.base_send_discord(webhook(), content)
    return


def main():
    try:
        with harp_chromium_page() as page:
            for idpw in constants.IDPW:
                id = idpw["id"]
                pw = idpw["pw"]
                name = idpw["name"]
                info(f"ID: {id}  団体名: {name} ")

                login(page, id, pw)
                list(page, id, name)
                logout(page)
                time.sleep(10)
    except Exception as e:
        print(e)


if __name__ == "__main__":
    main()
