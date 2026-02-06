import re
import time
import config
from selenium import webdriver
from fake_useragent import UserAgent
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from log import info, error, debug, fail
from bs4 import BeautifulSoup

#---------------------------
# ログイン情報の使用index取得
#---------------------------
def define_login_info(sports):
    with open(config.INDEX_TEXT.format(sports=sports), "r", encoding="UTF-8") as file:
        index = file.readline().strip()
        return int(index)

#---------------------------
# 配列からIDとPWを返す
#---------------------------
def get_id_pw(login_info, sports):
    index = define_login_info(sports)
    if index > len(login_info) - 1:
        index = 0
        # 修正処理を入れるか悩ましい
    return login_info[index]["id"], login_info[index]["pw"]

#---------------------------
# ログイン情報の使用index上書き
#---------------------------
def overwrite_index_txt(login_info, sports):
    index = define_login_info(sports)
    index += 1
    if index > len(login_info) - 1:
        index = 0
    with open(config.INDEX_TEXT.format(sports=sports), "w", encoding="UTF-8") as file:
        file.write(str(index) + "\n")

#---------------------------
# 利用可能を削除
#---------------------------
def del_suffix(title_attribute):
    suffix = "利用可能"
    if title_attribute.endswith(suffix):
        title_attribute = title_attribute[:-len(suffix)]
    return title_attribute

#-------------------------------------------
# XPATHフィールドの存在チェック 存在=True
#-------------------------------------------
def exist_xpath(driver, xpath, wait_time):
    try:
        WebDriverWait(driver, wait_time).until(EC.element_to_be_clickable((By.XPATH, xpath)))
        #debug("EXIST xpath:", xpath)
        return True # EXIST
    except StaleElementReferenceException:
        debug("StaleElementReferenceException発生")
        time.sleep(0.3)
    except TimeoutException:
        debug("NOT EXIST xpath:", xpath)
        return False # NOT EXIST

#-------------------------------------------
# 利用可能存在チェック
#-------------------------------------------
def exist_available(driver):
    return exist_xpath(driver, '//button[contains(@title," 利用可能")]', 5)

#-------------------------------------------
# 支払方法ボタン存在チェック
#-------------------------------------------
def exist_payment_method(driver):
    return exist_xpath(driver, '//span[contains(text(),"支払方法へ")]', 10)

#-------------------------------------------
# 申込確定ボタン存在チェック
#-------------------------------------------
def exist_apply(driver):
    return exist_xpath(driver, '//span[contains(text(),"申込確定")]', 10)
    
#-------------------------------------------
# 予約完了存在チェック
#-------------------------------------------
def exist_complete(driver):
    return exist_xpath(driver, '//div[@role="alert"]//strong[text()="予約申込が完了しました。"]', 10)

#---------------------------
# XPATHボタンを押下
#---------------------------
def click_xpath_button(driver, wait_time, xpath, webhook_url, facility_info, attribute):
    try:
        xpath_button = WebDriverWait(driver, wait_time).until(EC.element_to_be_clickable((By.XPATH, xpath)))
        #debug(facility_info, f"[ {attribute} ]ボタン有")
        xpath_button.click()
        return True
    except TimeoutException as e:
        #debug(facility_info, f"[ {attribute} ]ボタン無")
        if webhook_url:
            fail(facility_info, f"[ {attribute} ]", webhook_url=webhook_url)
        return False

#---------------------------
# ダイアログボタン押下
#---------------------------
def base_click_text_button(driver, text, webhook_url=None, facility_info=None,  wait_time=2):
    return click_xpath_button(driver, wait_time, f'//span[contains(text(),"{text}")]', webhook_url, facility_info, text)

#---------------------------
# キャンセルボタンを押下 (復元しない)
#---------------------------
def click_cancel_button(driver):
    base_click_text_button(driver, "キャンセル", wait_time=0.8)

#---------------------------
# スキップボタンを押下
#---------------------------
def click_skip_button(driver):
    base_click_text_button(driver, "スキップ", wait_time=0.8)

#---------------------------
# "〇"を押下
#---------------------------
def click_available_button(driver, webhook_url, facility_info):
    return click_xpath_button(driver, 8, '//button[contains(@title," 利用可能")]', webhook_url, facility_info, "〇")
#---------------------------
# 確認を押下
#---------------------------
def click_confirm_button(driver, webhook_url, facility_info):
    return base_click_text_button(driver, "確認", webhook_url=webhook_url, facility_info=facility_info)

#---------------------------
# 予約申込を押下
#---------------------------
def click_reserve_button(driver, webhook_url, facility_info):
    return base_click_text_button(driver, "予約申込", webhook_url=webhook_url, facility_info=facility_info, wait_time=5)

#---------------------------
# 支払方法を押下
#---------------------------
def click_payment_method_button(driver, webhook_url, facility_info):
    return base_click_text_button(driver, "支払方法へ", webhook_url=webhook_url, facility_info=facility_info)

#---------------------------
# 申込確定押下
#---------------------------
def click_apply_button(driver, webhook_url, facility_info):
    return base_click_text_button(driver, "申込確定", webhook_url=webhook_url, facility_info=facility_info)

#-------------------------------------------------
# INPUT or CHECKBOX (CALM DOWN)
#--------------------------------------------------
def input_xpath_field(driver, wait_time, xpath, value):
    try:
        field = WebDriverWait(driver, wait_time).until(EC.presence_of_element_located((By.XPATH, xpath)))
        if value: # INPUT FIELD 
            field.send_keys(value) 
        else: # CHECKBOX
            driver.execute_script("arguments[0].scrollIntoView(true);", field)
            time.sleep(1)
            driver.execute_script("arguments[0].click();", field)
        time.sleep(1)
        return True
    except TimeoutException:
        debug(f"Timeout input_xpath_field:{xpath}")
        return False


#---------------------------
# Incapsulaを排除
#---------------------------
def fetch_url_with_retry(driver, url, max_retries=20, delay=2):
    # リトライ回数分ループ
    for attempt in range(max_retries):
        try:
            driver.get(url)
            time.sleep(0.5)
            
            # Incapsulaによるエラーページの確認
            if "Incapsula" in driver.page_source:
                info(f"Incapsulaによってブロックされました。リトライします... (試行回数: {attempt + 1})")
                time.sleep(delay)  # 少し待ってから再試行
            else:
                #info(f"ロード成功：[{url}]")
                return driver.page_source  # 正常にページが取得できた場合、レスポンスを返す
        except Exception as e:
            error(f"リクエスト中にエラーが発生しました: {e}")
            break
    
    error("最大リトライ回数に達しました。")
    return None


#---------------------------
# xpath id input部品
#---------------------------
def input_xpath_id(driver, number_list, info): 
    base_xpath = '//*[@id="input-{number}"]'
    for number in number_list:
        if input_xpath_field(driver, 1, base_xpath.format(number=number), info):
            return True
        else:
            debug("FALSE input-", number)
    return False
    
# ========================
# soupを出力
# ========================
def get_soup(driver):
    html = driver.page_source
    soup = BeautifulSoup(html, "html.parser")
    return soup
    
# ========================
# チーム名を出力
# ========================
def get_teamname(driver):
    elements = get_soup(driver).find_all("strong",class_="text-truncate")
    for e in elements:
        if e.get_text:
            debug(e.get_text(strip=True))
            return True
        else:
            return False
        
# ========================
# エラーテキストを出力
# ========================
def get_error_text(driver):
    error_div = get_soup(driver).find('div', class_='error--text')
    if error_div and error_div.find('strong'):
        error_message = error_div.find('strong').text.strip()
    else:
        error_message = "取得できませんでした"
    return error_message
    
# ========================
# 時間を出力
# ========================
#def getTargetTime2(driver):
#    for frame in getsoup(driver).find_all("span", class_="AvailabilityFrameSet_frame_content"):
#        if "利用可能" in frame.get_text():
#            times = frame.find_all("time")
#            if len(times) >= 2:
#                start = times[0].get_text(strip=True)
#                end = times[1].get_text(strip=True)
#                return (f"{start}～{end}")
#    else:
#        return "日時不明"

# ========================
# 面と時間を出力
# ========================
def get_side_time(driver):
    
    subtitle = get_soup(driver).find("div", class_="v-list-item__subtitle")
    if subtitle:
        text = subtitle.get_text(separator='', strip=True)
        clean_text = ' '.join(text.replace('\xa0', ' ').split())
        clean_text = clean_text.replace("体育館", "")
        clean_text = re.sub(r"\d{4}/\d{1,2}/\d{1,2}\(.\)", "", clean_text)
        return clean_text
    else:
        return "subtitleが空"

#    location_span = get_soup(driver).find('span', class_='font-weight-bold')
#    if location_span:
#        location_text = location_span.get_text(strip=True) if location_span else ""
#        debug(f"location_text: {location_text}")
#        time_span = getsoup(driver).find('span', class_='InputRange is-time')
#        time_text = time_span.get_text(strip=True) if time_span else ""
#        debug(f"time_text: {time_text}")
#        location_parts = location_text.split()
#        target_location = ""
#        if len(location_parts) >= 2:
#            target_location = location_parts[-1]
#        result = f"{target_location.strip()} [{time_text.strip()}]"
#        return result
#    else:
#        return "側と時間不明"

#---------------------------
# ログイン
#---------------------------
def login(driver, id, pw):
    harp = "https://yoyaku.harp.lg.jp/sapporo/Login"
    page = fetch_url_with_retry(driver, harp)
    x_id_list = ['20', '21'] 
    x_pw_list = ['24', '25']
    if input_xpath_id(driver, x_id_list, id) and input_xpath_id(driver, x_pw_list, pw) and input_xpath_id(driver, x_pw_list, Keys.RETURN):
        info("ログイン成功")
        return True
    return False

#---------------------------
# Chromeのオプションを付与
#---------------------------
def get_chrome_options():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')  # ヘッドレスモードで実行するためのオプション追加 
    #options.add_argument('--start-maximized')
    options.add_argument('--window-size=960,1000')
    #options.add_argument('--window-position=-2400,-2400')
    options.add_argument('--blink-settings=imagesEnabled=false')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--guest')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('referer=https://www.google.com/')
    ua = UserAgent()
    user_agent = ua.random  # ランダムなユーザーエージェントを取得
    options.add_argument(f'--user-agent={user_agent}')
    
    #新規追加
    options.page_load_strategy = 'eager'
    options.add_argument('--disable-blink-features=AutomationControlled')

    # 不要?
    #options.add_argument('--disable-javascript')
    return options
 
