import os
import time
import re
import sys
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import utils
from x_component import (
    click_skip_button,
    login,
    get_chrome_options,
    click_cancel_button,
    input_xpath_id,
    click_confirm_button,
    base_click_text_button,
    exist_apply,
    click_apply_button,
    exist_xpath,
)
from lottery_config import lottery_info
from log import info, error, debug, fail


# ========================
# 検索日付を取得
# ========================
def get_lottery_ud():
    year, month, day, _ = utils.get_current()
    month += 1
    if month > 12:  # 当月が12月なら、翌年の1月を指定
        year += 1
        month = 1
    return f"{year}-{month:02d}"


# -------------------------------------------
# 予約完了存在チェック
# -------------------------------------------
def exist_complete(driver):
    info("抽選申込完了 有")
    return exist_xpath(
        driver, '//div[@role="alert"]//strong[text()="抽選申込が完了しました。"]', 10
    )


# ========================
#
# ========================
def click_lottery_available(driver, headers):
    try:
        xpath_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"//td[@headers='{headers}']//button[contains(@title,'21時45分')]",
                )
            )
        )
        xpath_button.click()
        return True
    except TimeoutException as e:
        return False


# ---------------------------
# 抽選申込存在チェック
# ---------------------------
def exist_lottery(driver):
    return exist_xpath(driver, '//span[contains(text()," 抽選申込へ")]', 15)


# ---------------------------
# 抽選申込を押下
# ---------------------------
def click_lottery_button(driver, webhook_url, facility_info):
    return base_click_text_button(
        driver,
        " 抽選申込へ",
        webhook_url=webhook_url,
        facility_info=facility_info,
        wait_time=8,
    )


# ========================
#
# ========================
def input_people(driver, headers, webhook_url):
    xpath_membercount_list = ["54", "55"]
    if not input_xpath_id(driver, xpath_membercount_list, "15"):
        fail(headers, "人数入力", webhook_url=webhook_url)
        # debug(driver.page_source)
        return False
    return True


# ========================
#
# ========================
def input_check(driver, headers, webhook_url):
    xpath_checkbox_list = ["54", "55"]
    if not input_xpath_id(driver, xpath_checkbox_list, ""):
        fail(headers, "チェックボックス", webhook_url=webhook_url)
        return False
    if not click_apply_button(driver, webhook_url, headers):
        return False
    return True


# ========================
#
# ========================
def try_lottery(driver, webhook_url, headers):
    if not click_lottery_available(driver, headers):
        return False
    if not click_confirm_button(driver, webhook_url, headers):
        return False
    if not click_lottery_button(driver, webhook_url, headers):
        return False
    info("予約詳細画面遷移中")
    return True


# ========================
#
# ========================
def main():

    webhook_url = "https://discord.com/api/webhooks/1342776807023185920/wW6WKCBQswIKEfTkdDYrWBuLYgadwO2wGUJK6E9Dc5C4mEE4GV_fhEOhOWw2DfN2kYpc"

    options = get_chrome_options()

    with webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()), options=options
    ) as driver:
        login_infos = lottery_info["login_info"]
        for login_info in login_infos:
            id = login_info["id"]
            pw = login_info["pw"]
            #debug(id, pw)
            # ログイン情報を取得し、その数分ループ
            schedules_dict = lottery_info["school_info"]["schedules"]
            # ログイン
            login(driver, id, pw)

            info(f"★★★★ {id} ★★★★", webhook_url=webhook_url)

            for fid, schedules in schedules_dict.items():
                info(f"Facility ID: {fid}")

                for schedule in schedules:
                    date = f"{get_lottery_ud()}-{schedule['date']}"
                    url = f"https://yoyaku.harp.lg.jp/sapporo/FacilityAvailability/Index/011002/{fid}?u%5B0%5D={schedule['sports_id']}&ptn=2&d={date}"

                    driver.get(url)
                    click_cancel_button(driver)
                    click_skip_button(driver)

                    headers = f"050-{schedule['side']}-{date}-head"
                    msg = f"{fid} {date}" 
                    #print(headers)

                    if not try_lottery(driver, webhook_url, headers):
                        continue
                    # 存在チェック
                    if exist_lottery(driver):
                        info(msg, "既に抽選申込済", webhook_url=webhook_url)
                        continue
                    if not input_people(driver, headers, webhook_url):
                        continue
                    if not click_confirm_button(driver, webhook_url, headers):
                        continue
                    # 存在チェック
                    if not exist_apply(driver):
                        fail(msg, "申込確定が存在しません", webhook_url=webhook_url)
                        continue
                    if not input_check(driver, headers, webhook_url):
                        continue
                    # 存在チェック
                    if exist_complete(driver):
                        info(msg, "抽選申込完了", webhook_url=webhook_url)


if __name__ == "__main__":
    main()
