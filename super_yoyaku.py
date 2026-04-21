import re
import sys
import constants
import config
import utils
import requests
import calendar
from bs4 import BeautifulSoup
from datetime import datetime, date, timedelta, time
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from integrate_reserved_gym import integrate_txt
from log import info, error, debug, fail, terminal_step
from x_component import (
    harp_chromium_page,
    goto_resilient,
    del_suffix,
    login,
    exist_xpath,
    harp_tsuduki_xpath_wait_sec,
    harp_facility_list_first_timeout_ms,
    harp_headless_extended_waits,
    input_xpath_id,
    click_skip_button,
    click_cancel_button,
    click_available_button,
    click_confirm_button,
    click_reserve_button,
    click_payment_method_button,
    click_apply_button,
    exist_payment_method,
    exist_apply,
    get_id_pw,
    overwrite_index_txt,
    exist_complete,
    get_teamname,
    get_error_text,
    #getTargetTime,
    get_side_time,
)

# ========================
# 今日の予約を許可する時間判定
# ========================
def judge_include_today():
    hour = 17
    if datetime.now().hour >= hour: # hour時以降の場合強制終了
        return False
    return True

# ========================
# 年と月のチェック
# ========================
def check_year_month(year, month):
    if month > 12:
        month = 1
        year += 1
    return year, month

# ========================
# +１日する
# ========================
def add_1day(year, month, usd_day):
    _, last_day = calendar.monthrange(year, month)
    usd_day += 1
    if usd_day > last_day:
        usd_day = 1
        month += 1
        year, month = check_year_month(year, month)
    return year, month, usd_day

# ========================
# 除外日のチェック
# ========================
def check_ex_dates(dates_list, usd_day):
    year, month, day, _ = utils.get_current()
    usd_year = year
    usd_month = month
    if day > usd_day:
        usd_day = day
    if not judge_include_today():
        usd_year, usd_month, usd_day = add_1day(usd_year, usd_month, usd_day)
    while True:
        date_str = f"{usd_month}月{usd_day}日"
        # 3/1を土曜とすると2月の日曜の最大値は2/23
        if any(date_str in ex_date for ex_date in dates_list) or(usd_day >= 23 and day > usd_day):
            usd_year, usd_month, usd_day = add_1day(usd_year, usd_month, usd_day)
        else:
            break
    return usd_year, usd_month, usd_day

# ========================
# カレンダーの左上の日を取得
# ========================
def get_calendar_start(year, ued_month): 
    # その月の最初の日
    first_day = date(year, ued_month, 1)
    # 曜日を取得 (0=月曜, 6=日曜)
    weekday = first_day.weekday()
    days_to_sunday = (weekday + 1) % 7
    start_date = first_day - timedelta(days=days_to_sunday)
    return start_date.day

# ========================
# 検索日付を取得
# ========================
def get_ud_usd_ued(sports=None):
    year, month, day, _ = utils.get_current()
    usd_year = year
    usd_month = month
    usd_day = day
    ued_year = year
    ued_month = month
    if day >= 26:  # 当日が26日以降なら、翌月のカレンダーの左上の日付を指定 
        ued_month += 1
        ued_year, ued_month = check_year_month(ued_year, ued_month)
        usd_day = get_calendar_start(ued_year, ued_month)
    #ued_year, ued_month = check_year_month(year, ued_month)
    if sports:
        usd_year, usd_month, usd_day = check_ex_dates(get_excluded_dates(sports), usd_day) 
    _, last_day = calendar.monthrange(year, ued_month)
    ued = (f"{ued_year}-{ued_month}")
    
    return ued, f"{usd_year}-{usd_month}-{usd_day}", f"{ued}-{last_day}"

# ========================
# 定数を取得
# ========================
def get_constants(sports):
    cfg = config.SPORTS_SETTINGS[sports]
    return cfg["sports_id"], cfg["webhook_url"], cfg["target_schools"]

#---------------------------
# 動作確認用WEBHOOK取得
#---------------------------
def get_doukaku_url(sports):
    cfg = config.SPORTS_SETTINGS[sports]
    return cfg["doukaku_webhook_url"]

# ========================
# ログイン情報を取得
# ========================
def get_login_info(sports):
    cfg = constants.SPORTS_SETTINGS[sports]
    return cfg["login_info"]

# ========================
# 除外日リストを取得
# ========================
def get_excluded_dates(sports):
    cfg = constants.SPORTS_SETTINGS[sports]
    ex_list = list(set(constants.COMMON_EXCLUDED_DATES + cfg["excluded_dates"]))
    #debug(f"ex_list:{ex_list}")
    return ex_list
# ========================
# 詳細な日付を作成
# ========================
def create_d(exec_date):
    this_year, this_month, _, _ = utils.get_current()
    match = re.search(r"(\d+)月(\d+)日", exec_date)
    year = this_year
    month = int(match.group(1))
    day = int(match.group(2))
    if this_month == 12 and month == 1:
        year += 1
    return f"{year}-{month:02d}-{day:02d}"

# ========================
# 予約学校名を取得
# ========================
def get_school_name(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    return soup.find("a", class_="h-ctDeep headline").text
    
# ========================
# 一覧のURLを生成
# ========================
def generate_overview_url(sports):
    sports_id, _, target_schools = get_constants(sports)
    elements = []
    elements.append(config.OVERVIEW_URL_FIRST_PART.format(sports_id=sports_id))
    for index, school_id in enumerate(target_schools):
        elements.append(config.OVERVIEW_URL_SECOND_PART.format(index=index, school_id=school_id))
    _, usd, ued = get_ud_usd_ued(sports)
    elements.append(config.NEO_OVERVIEW_URL_THIRD_PART.format(usd=usd, ued=ued))
    overview_url = "".join(elements)
    return overview_url

# ========================
# 予約申込押下
# ========================
def try_reservation(page, facility_info, webhook_url):
    if not click_available_button(page, webhook_url, facility_info):
        return False
    # subtitle出るタイミング
    if not click_confirm_button(page, webhook_url, facility_info):
        return False
    if not click_reserve_button(page, webhook_url, facility_info):
        debug(page.content())
        return False
    #info(f"時間：{getTargetTime(page)}")
    if not exist_payment_method(page):
        fail(facility_info, get_error_text(page), webhook_url=webhook_url)
        return False
    info("予約詳細画面遷移中")
    return True

# ========================
# 予約詳細画面入力
# ========================
def enter_details(page, facility_info, webhook_url):
    # 以下予約ほぼ確定画面
    xpath_membercount_list = ['61', '62']
    if not input_xpath_id(page, xpath_membercount_list, "12"):
        fail(facility_info, "人数入力", webhook_url=webhook_url)
        debug(page.content())
        return False

    xpath_supplement_list = ['67', '68']
    if not input_xpath_id(page, xpath_supplement_list, "なし"):
        fail(facility_info, "補足入力欄", webhook_url=webhook_url)
        debug(page.content())
        return False

    if not click_payment_method_button(page, webhook_url, facility_info):
        return False
    info("支払方法選択画面遷移中")
    return True

# ========================
# 支払方法へ押下
# ========================
def select_payment_method(page, facility_info, webhook_url):
    if not click_confirm_button(page, webhook_url, facility_info):
        return False
    if not exist_apply(page):
        fail(facility_info, "申込確定が存在しません", webhook_url=webhook_url)
        return False
    info("申込確定画面遷移中")
    return True

# ========================
# 申込確定押下
# ========================
def go_appllication(page, facility_info, webhook_url):
    xpath_checkbox_list = ['51', '52']
    if not input_xpath_id(page, xpath_checkbox_list, ""):
        fail(facility_info, "チェックボックス", webhook_url=webhook_url)
        debug(page.content())
        return False
    if not click_apply_button(page, webhook_url, facility_info):
        return False
    if not exist_complete(page):
        fail(facility_info, "予約画面[ 申込確定 ] 押下不可 予約申込完了失敗", webhook_url=webhook_url)
        return False
    info("予約申込完了")
    return True

# ========================
# 予約成功時処理
# ========================
def apply_success(login_id, facility_info, webhook_url, sports):
    with open(
        config.EACH_RESERVED_TEXT.format(sports=sports), "a", encoding="UTF-8"
    ) as f:
        f.write(facility_info + "\n")
    info("@everyone\n", facility_info, webhook_url=webhook_url, title=f"【体育館予約完了】ID: {login_id}")
    login_info_id, _ = get_id_pw(get_login_info(sports), sports)
    if login_id == login_info_id: # 次回ログイン時のログインIDの変更
        overwrite_index_txt(get_login_info(sports), sports)

# ========================
# 予約処理
# ========================
def base_yoyaku_exec(page, login_id, facility_info, webhook_url, sports):
    #info("try: 予約処理開始")
    info(facility_info, webhook_url=webhook_url, title="【体育館予約開始】")
    if not try_reservation(page, facility_info, webhook_url):
        return
    if not enter_details(page, facility_info, webhook_url):
        return
    if not select_payment_method(page, facility_info, webhook_url):
        return
    if go_appllication(page, facility_info, webhook_url):
        facility_info += get_side_time(page)
        debug(f"予約情報 {get_side_time(page)}")
        apply_success(login_id, facility_info, webhook_url, sports)   

# ========================
# 予約する日にちを判定
# ========================
def judge_exec_date(exec_date, sports, ret_school_name):
    for excluded_date in get_excluded_dates(sports):
        #debug(f"exec_date: {exec_date}")
        debug(f"除外日: {excluded_date}")
        if excluded_date in exec_date:
            # n時までなら今日の予約を許可
            if "今日" in exec_date and judge_include_today():
                debug(f"予約対象: {ret_school_name} {exec_date}")
                return True
            # 特例の学校は予約する
            #if any(s in ret_school_name for s in constants.SPECIAL_SCHOOLS):
            #        return True
            return False
    return True

# ========================
# 今日の扱い、予約済みを判定
# ========================
def judge_append(sports, ret_school_name, exec_date_list):
    _, webhook_url, _ = get_constants(sports)
    ret_exec_date_list = []
    with open(
        config.COM_RESERVED_TEXT, "r", encoding="UTF-8"
    ) as file:
        lines = file.readlines()
    for exec_date in exec_date_list:
        exec_date = exec_date.strip()
        facility_info = f"{ret_school_name}：{exec_date}"
        match = re.search(r"\d+月\d+日", exec_date)
        j_exec_date = match.group()
        debug(f"j_exec_date: {j_exec_date}")
        info("【体育館空き情報】", facility_info)
        if not judge_exec_date(exec_date, sports, ret_school_name):
            info(facility_info, "除外日でスキップ")
            continue

        # TODO 移動
        if any(facility_info in line.strip() for line in lines):
            info(facility_info, "予約済みでスキップ")
            continue
        ret_exec_date_list.append(exec_date)
    return ret_exec_date_list

# ========================
# 利用可能な日付を返す
# ========================
def get_available_dates(page):
    exec_date_list = []
    try:
        loc = page.locator('xpath=//button[contains(@title,"利用可能")]')
        loc.first.wait_for(
            state="attached",
            timeout=9_000 if harp_headless_extended_waits() else 6_000,
        )
        for i in range(loc.count()):
            exec_date = del_suffix(loc.nth(i).get_attribute("title"))
            exec_date_list.append(exec_date)
    except PlaywrightTimeoutError:
        info("利用可能が見つかりません(一覧にはあったのに…)")
    return exec_date_list

# ========================
# カレンダーの〇の日付を取得
# ========================
def find_available_dates(page, sports, month_url):
    goto_resilient(page, month_url)
    info("カレンダー画面遷移中")
    click_skip_button(page)
    exec_date_list = get_available_dates(page)
    ret_school_name = get_school_name(month_url)
    ret_exec_date_list = judge_append(sports, ret_school_name, exec_date_list)

    return ret_exec_date_list, ret_school_name

# ========================
# カレンダー画面表示、日付遷移
# ========================
def each_calender_open(page, login_id, sports, facility_numbers):
    sports_id, webhook_url, _ = get_constants(sports)
    ud, _, _ = get_ud_usd_ued()
    for facility_number in facility_numbers:
        month_url = config.MONTH_URL.format(facility_number=facility_number, sports_id=sports_id, ud=ud)
        exec_date_list, school_name = find_available_dates(page, sports, month_url)
        for exec_date in exec_date_list:
            click_cancel_button(page) # 復元しない
            yoyaku_exec(page, login_id, sports, exec_date, school_name, facility_number)


# ========================
# 予約する学校リストを返す
# ========================
def identify_element(page, sports):
    _, webhook_url, _ = get_constants(sports)
    facility_numbers = []
    # 要素を抽出
    loc = page.locator('span[id*="facility-"]')
    try:
        loc.first.wait_for(timeout=harp_facility_list_first_timeout_ms())
    except PlaywrightTimeoutError:
        return facility_numbers
    for i in range(loc.count()):
        element = loc.nth(i)
        info("found:", "一覧", element.inner_text())
        id_attr = element.get_attribute("id")
        match = re.search(r"facility-(\d+)-(\d+)", id_attr or "")
        if not match:
            continue
        facility_number = match.group(2)
        facility_numbers.append(facility_number)
    return facility_numbers


# ========================
# 予約可能な学校を探す
# ========================
def find_available_schools(page, sports):
    ou = generate_overview_url(sports)
    terminal_step("一覧: goto 開始 len(url)=", len(ou), prefix="STEP")
    goto_resilient(page, ou)
    try:
        pu = page.url
        pt = page.title()
        body = page.content()
    except Exception as e:
        pu, pt, body = "?", "?", ""
        terminal_step("一覧: page 情報取得失敗", repr(e), prefix="STEP")
    terminal_step(
        "一覧: goto 後 url=",
        pu,
        "title=",
        pt[:120] if pt else "",
        "html_len=",
        len(body),
        "Incapsula=",
        ("Incapsula" in body) if body else False,
        prefix="STEP",
    )
    # 「つづきを表示」が見える＝一覧がすべて表示された合図。クリックはしない（UI 上は折りたたみ用の別用途）。
    ts_sec = harp_tsuduki_xpath_wait_sec()
    terminal_step("一覧: つづきを表示(合図) xpath 待ち sec=", ts_sec, prefix="STEP")
    if not exist_xpath(
        page, '//span[contains(text(),"つづきを表示")]', ts_sec
    ):
        terminal_step(
            "一覧: つづきを表示 不在（未ログイン・別画面・未ロードの可能性）",
            prefix="STEP",
        )
        error("つづきを表示が表示されません")
        raise RuntimeError("一覧表示エラー")
    terminal_step("一覧: 一覧ロード合図OK → identify", prefix="STEP")
    try:
        page.wait_for_load_state(
            "domcontentloaded",
            timeout=8_000 if harp_headless_extended_waits() else 3_000,
        )
    except PlaywrightTimeoutError:
        pass
    found = identify_element(page, sports)
    terminal_step("一覧: identify 施設数", len(found), prefix="STEP")
    return found

# ========================
# 予約処理呼び出し
# ========================
def yoyaku_exec(page, login_id, sports, exec_date, school_name, facility_number):
    sports_id, webhook_url, _ = get_constants(sports)

    date_url = config.DATE_URL.format(
        facility_number=facility_number, sports_id=sports_id, d=create_d(exec_date)
    )
    debug(date_url)
    goto_resilient(page, date_url)
    info("日付画面遷移中")
    click_skip_button(page)
    #facility_info = f"{school_name}：{exec_date} {getTargetTime(page)}"
    facility_info = f"{school_name}：{exec_date}"
    base_yoyaku_exec(page, login_id, facility_info, webhook_url, sports)
    
# ========================
# 予約実行処理（ループ用）
# ========================
def base_loop_yoyaku_exec(page, login_id, sports):
    # 予約可能な学校を探す
    facility_numbers = ""
    try:
        facility_numbers = find_available_schools(page, sports)
    except RuntimeError as e:
        return False
    if facility_numbers:
        # 予約処理
        each_calender_open(page, login_id, sports, facility_numbers)
    else:
        info("一覧に予約可能な学校がありません")
    return True

# ========================
# 予約実行処理（ループ用）
# ========================
def loop_yoyaku_exec(page, login_id, sports, webhook_url):
    count = 0
    while True: 
        count += 1
        info(f"ID: {login_id} 動作中 {count} ", webhook_url=webhook_url)
        info("---------", sports, count, "------------")
        #base_loop_yoyaku_exec(page, login_id, sports)
        if not base_loop_yoyaku_exec(page, login_id, sports):
            break
        get_teamname(page)
        #if not get_teamname(page):
        #    break
        if datetime.now().hour >= 23: # 23時以降の場合強制終了
            break
        if count < 75: 
            continue
        if datetime.now().second > 55: # 55秒以降の場合再始動
            break

# ========================
# メイン
# ========================
def main():
    print("===========================================")
    if len(sys.argv) != 2:
        error("引数が1つ以外です。")
        return

    now = datetime.now()
    if now.day == 26 and now.time() < time(9, 15):
        debug("26日 9:00-9:30")
        return
    else:
        debug("26日 9:00-9:30以外")

    sports = sys.argv[1]
    terminal_step("main: sports=", sports, prefix="STEP")
    info(f"URL: : {generate_overview_url(sports)}")
    ope_webhook_url = get_doukaku_url(sports)
    info(f"==== 処理開始 ==== ", webhook_url=ope_webhook_url)
    id, pw = get_id_pw(get_login_info(sports), sports) 
    info(f"ID: {id} ログイン ", webhook_url=ope_webhook_url)
    try:
        with harp_chromium_page() as page:
            login(page, id, pw)
            loop_yoyaku_exec(page, id, sports, ope_webhook_url)
    except Exception as e:
        print(e)
    
    integrate_txt(sports)
    info(f"==== 処理終了 ==== ", webhook_url=ope_webhook_url)

if __name__ == "__main__":
    main()
