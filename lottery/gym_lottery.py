import os
import sys
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import utils
from x_component import (
    click_skip_button,
    login,
    harp_chromium_page,
    goto_resilient,
    click_cancel_button,
    input_xpath_id,
    click_confirm_button,
    base_click_text_button,
    exist_apply,
    click_apply_button,
    exist_xpath,
)
from lottery_config import lottery_info
from log import info, debug, fail

# input_xpath_id 内の locator 待ち（秒）— 人数入力用
_LOTTERY_FIELD_WAIT = 60.0
# チェック: probe で無い id を即スキップし、命中後は長い wait_for を省略する
_CHECKBOX_FIELD_WAIT = 5.0
_CHECKBOX_PROBE_WAIT = 0.35
# 人数欄は probe のあと通常の visible 待ち
_PEOPLE_PROBE_WAIT = 2.5

# 人数欄が見えるまでの待ち（ミリ秒）
_PEOPLE_FORM_WAIT_MS = 180_000


# ---------------------------
# 重複抽選申込制限エラー（サーバ側バリデーション）
# ---------------------------
def duplicate_lottery_limit_error_visible(page: Page) -> bool:
    loc = page.locator(
        'xpath=//div[contains(@class,"error--text")]//strong[contains(text(),"重複抽選申込制限")]'
    )
    try:
        if loc.count() == 0:
            return False
        return loc.first.is_visible()
    except Exception:
        return False


def skip_if_duplicate_lottery_limit(
    page: Page, msg: str, webhook_url: str
) -> bool:
    """重複制限なら True（呼び出し側は continue）"""
    if duplicate_lottery_limit_error_visible(page):
        info(
            msg,
            "重複抽選申込制限のため次の日程へ",
            webhook_url=webhook_url,
        )
        return True
    return False


# ========================
# 検索日付を取得
# ========================
def get_lottery_ud():
    year, month, day, _ = utils.get_current()
    month += 1
    if month > 12:
        year += 1
        month = 1
    return f"{year}-{month:02d}"


# -------------------------------------------
# 予約完了存在チェック
# -------------------------------------------
def exist_complete(page: Page):
    info("抽選申込完了 有")
    return exist_xpath(
        page, '//div[@role="alert"]//strong[text()="抽選申込が完了しました。"]', 10
    )


# ========================
#
# ========================
def click_lottery_available(page: Page, headers):
    try:
        loc = page.locator(
            f"xpath=//td[@headers='{headers}']//button[contains(@title,'21時45分')]"
        )
        loc.first.click(timeout=10_000)
        return True
    except PlaywrightTimeoutError:
        return False


# ---------------------------
# カレンダー上で当該枠が既に抽選申込済み表示か（セル内テキストのみ）
# 「 抽選申込へ」は操作ボタン文言のため、申込済みフラグには使わない
# ---------------------------
def already_lottery_applied_on_grid(page: Page, headers: str) -> bool:
    loc = page.locator(f"xpath=//td[@headers='{headers}']")
    if loc.count() == 0:
        return False
    try:
        text = loc.first.inner_text(timeout=5_000)
    except Exception:
        return False
    markers = (
        "抽選申込済",
        "抽選済",
        "申込済",
        "申し込み済",
        "申込み済",
    )
    return any(m in text for m in markers)


# ---------------------------
# 抽選申込を押下
# ---------------------------
def click_lottery_button(page: Page, webhook_url, facility_info):
    return base_click_text_button(
        page,
        " 抽選申込へ",
        webhook_url=webhook_url,
        facility_info=facility_info,
        wait_time=8,
    )


# ---------------------------
# 人数入力欄が出るか、重複抽選エラーが出るまで待つ
# 戻り値: "form" | "duplicate" | "timeout"
# ---------------------------
def wait_for_lottery_people_form(page: Page, timeout_ms: int = _PEOPLE_FORM_WAIT_MS) -> str:
    form = page.locator('xpath=//*[@id="input-53"]|//*[@id="input-54"]|//*[@id="input-55"]')
    dup = page.locator(
        'xpath=//div[contains(@class,"error--text")]//strong[contains(text(),"重複抽選申込制限")]'
    )
    either = form.or_(dup)
    try:
        either.first.wait_for(state="visible", timeout=timeout_ms)
    except PlaywrightTimeoutError:
        return "timeout"
    if duplicate_lottery_limit_error_visible(page):
        return "duplicate"
    try:
        if form.count() > 0 and form.first.is_visible():
            return "form"
    except Exception:
        pass
    return "timeout"


# ========================
#
# ========================
def input_people(page: Page, headers, webhook_url):
    xpath_membercount_list = ["53", "54", "55"]
    if not input_xpath_id(
        page,
        xpath_membercount_list,
        "15",
        field_wait=_LOTTERY_FIELD_WAIT,
        probe_wait=_PEOPLE_PROBE_WAIT,
    ):
        fail(headers, "人数入力", webhook_url=webhook_url)
        debug(page.content())
        return False
    return True


# ---------------------------
# 申込確定ボタン付近まで一気にスクロール（チェック対象を同じビューポートに寄せる）
# ---------------------------
def _scroll_apply_confirm_into_view(page: Page) -> None:
    loc = page.locator('xpath=//span[contains(text(),"申込確定")]')
    if loc.count() == 0:
        return
    try:
        loc.first.evaluate(
            "el => el.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' })"
        )
    except Exception:
        pass


# ========================
#
# ========================
def input_check(page: Page, headers, webhook_url):
    _scroll_apply_confirm_into_view(page)
    xpath_checkbox_list = ["53", "54", "55"]
    if not input_xpath_id(
        page,
        xpath_checkbox_list,
        "",
        field_wait=_CHECKBOX_FIELD_WAIT,
        probe_wait=_CHECKBOX_PROBE_WAIT,
    ):
        fail(headers, "チェックボックス", webhook_url=webhook_url)
        return False
    if not click_apply_button(page, webhook_url, headers):
        return False
    return True


def _wait_dom_settled(page: Page, timeout_ms: int = 30_000) -> None:
    try:
        page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)
    except PlaywrightTimeoutError:
        pass


# ========================
#
# ========================
def try_lottery(page: Page, webhook_url, headers):
    if not click_lottery_available(page, headers):
        return False
    _wait_dom_settled(page)
    if not click_confirm_button(page, webhook_url, headers):
        return False
    _wait_dom_settled(page)
    if not click_lottery_button(page, webhook_url, headers):
        return False
    info("予約詳細画面遷移中")
    _wait_dom_settled(page, timeout_ms=45_000)
    return True


# ========================
#
# ========================
def main():
    webhook_url = "https://discord.com/api/webhooks/1342776807023185920/wW6WKCBQswIKEfTkdDYrWBuLYgadwO2wGUJK6E9Dc5C4mEE4GV_fhEOhOWw2DfN2kYpc"

    # ヘッドレスは config.PLAYWRIGHT_HEADLESS（x_component.default_playwright_headless）
    with harp_chromium_page() as page:
        page.set_default_timeout(120_000)
        login_infos = lottery_info["login_info"]
        for login_info in login_infos:
            id = login_info["id"]
            pw = login_info["pw"]
            schedules_dict = lottery_info["school_info"]["schedules"]
            login(page, id, pw)

            info(f"★★★★ {id} ★★★★", webhook_url=webhook_url)

            for fid, schedules in schedules_dict.items():
                info(f"Facility ID: {fid}")

                for schedule in schedules:
                    date = f"{get_lottery_ud()}-{schedule['date']}"
                    url = f"https://yoyaku.harp.lg.jp/sapporo/FacilityAvailability/Index/011002/{fid}?u%5B0%5D={schedule['sports_id']}&ptn=2&d={date}"

                    goto_resilient(page, url)
                    click_cancel_button(page)
                    click_skip_button(page)
                    _wait_dom_settled(page)

                    headers = f"050-{schedule['side']}-{date}-head"
                    msg = f"{fid} {date}"

                    if already_lottery_applied_on_grid(page, headers):
                        info(
                            msg,
                            "カレンダー上は抽選申込済み表示のためスキップ",
                            webhook_url=webhook_url,
                        )
                        continue
                    if not try_lottery(page, webhook_url, headers):
                        continue
                    if skip_if_duplicate_lottery_limit(page, msg, webhook_url):
                        continue
                    form_wait = wait_for_lottery_people_form(page)
                    if form_wait == "duplicate":
                        info(
                            msg,
                            "重複抽選申込があります",
                            webhook_url=webhook_url,
                        )
                        continue
                    if form_wait == "timeout":
                        fail(
                            msg,
                            "人数入力欄の表示待ちタイムアウト",
                            webhook_url=webhook_url,
                        )
                        continue
                    if not input_people(page, headers, webhook_url):
                        continue
                    if skip_if_duplicate_lottery_limit(page, msg, webhook_url):
                        continue
                    if not click_confirm_button(page, webhook_url, headers):
                        continue
                    if skip_if_duplicate_lottery_limit(page, msg, webhook_url):
                        continue
                    if not exist_apply(page):
                        if skip_if_duplicate_lottery_limit(page, msg, webhook_url):
                            continue
                        fail(msg, "申込確定が存在しません", webhook_url=webhook_url)
                        continue
                    if not input_check(page, headers, webhook_url):
                        continue
                    if skip_if_duplicate_lottery_limit(page, msg, webhook_url):
                        continue
                    if exist_complete(page):
                        info(msg, "抽選申込完了", webhook_url=webhook_url)


if __name__ == "__main__":
    main()
