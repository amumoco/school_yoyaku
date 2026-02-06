import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
)
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager

import utils
import constants
import send_discord
from log import info, error, debug, fail
from x_component import (
    get_chrome_options,
    login,
    exist_xpath,
    base_click_text_button
)

def webhook():
    return "https://discord.com/api/webhooks/1375060899458580520/Y0OqBsQzeelrRdxH0Ww9dQBRRjyYlkKL-miLueYTc2tbKiCtX7rr18d73amKzi3CUhFK"

def logout(driver):
    base_click_text_button(driver, "ログアウト", wait_time=1)

def filter(driver):
    datetime_list = []
    school_name_list = []
    
    url = "https://yoyaku.harp.lg.jp/sapporo/RequestStatuses/Index?t=1&p=1&s=20"
    driver.get(url)
    
    #pulldown = driver.find_element(By.XPATH, '//div[@class="v-select__slot"]')
    #driver.execute_script("arguments[0].click();", pulldown) 
    #riyoubi = driver.find_element(By.XPATH, '//div[@aria-posinset="2"]')
    #driver.execute_script("arguments[0].click();", riyoubi)
    
    time.sleep(2)
    dialog = driver.find_element(By.XPATH, '//button[@class="is-selectbox h-wFull v-btn v-btn--is-elevated v-btn--has-bg theme--light v-size--default"]')
    driver.execute_script("arguments[0].click();", dialog)
    honyoyaku = driver.find_element(By.XPATH, '//div[contains(text(),"本予約")]')
    driver.execute_script("arguments[0].click();", honyoyaku)
    time.sleep(2)
    #print(driver.page_source)
    

    try:
        __elements = WebDriverWait(driver, 10).until(EC.presence_of_all_elements_located((By.XPATH, '//div[@role="listitem"]')))
        yoyaku_datetimes = driver.find_elements(By.XPATH,'//div[@class="v-list-item__subtitle body-1"]')
        for yoyaku_datetime in yoyaku_datetimes:
            yoyaku_date = yoyaku_datetime.find_element(By.CSS_SELECTOR, "time").text
            yoyaku_time = yoyaku_datetime.find_element(By.CSS_SELECTOR, "span.InputContainer").text
            datetime_list.append(yoyaku_date + yoyaku_time)
        school_name = driver.find_elements(By.XPATH, '//div[@class="v-list-item__title headline mb-1"]')
        
        for school in school_name:
            school_name_list.append(school.text)
    except TimeoutException:
        info("予約なし")
    return datetime_list, school_name_list

def list(driver, id, name):
    title = f"==========================================\n【ID: {id}  団体名: {name} 】"
    body_list = []
    datetime_list, school_name_list = filter(driver)
    for date_time, school in zip(datetime_list, school_name_list):
        data = f"{date_time} {school} "
        date_str = data.split('(')[0]
        data_date = datetime.strptime(date_str, "%Y/%m/%d").date()
        today = datetime.now().date()
        if data_date > today:
            replace_data1 = data.replace("学校", "")
            replace_data2 = replace_data1.replace("/体育館", "")
            info(replace_data2)
            body_list.append(f"・{replace_data2} \n")
    
    sorted_data = sorted(body_list, key=lambda x: datetime.strptime(x.split('(')[0].lstrip("・"), "%Y/%m/%d"))
    body = "\n".join(sorted_data)
    content = f"{title}\n{body}"
    send_discord.base_send_discord(webhook(), content)
    return

def main():
    try:
        with webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()),options=get_chrome_options(),) as driver:
            for idpw in constants.IDPW:
                id = idpw["id"]
                pw = idpw["pw"]
                name = idpw["name"]
                info(f"ID: {id}  団体名: {name} ")
                
                login(driver, id, pw)
                list(driver, id, name)
                logout(driver)
                time.sleep(10)
    except Exception as e:
        print(e)
    

if __name__ == "__main__":
    main()

