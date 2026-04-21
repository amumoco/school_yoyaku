import re
import time
import config
from contextlib import contextmanager
from fake_useragent import UserAgent
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError, sync_playwright
from bs4 import BeautifulSoup

from log import info, error, debug, fail, terminal_step

# harp_chromium_page ブロック内でのみ True（ヘッドレス時の待ち・リトライ強化に使用）
_session_headless: bool | None = None


def harp_session_is_headless() -> bool:
    """現在のブラウザセッションがヘッドレスなら True（コンテキスト外は False）。"""
    return _session_headless is True


def harp_headless_extended_waits() -> bool:
    """ヘッドレスでも待ち・goto リトライを増やすか（サーバー既定は増やさない＝速い）。"""
    return harp_session_is_headless() and bool(
        getattr(config, "PLAYWRIGHT_HEADLESS_EXTENDED_WAITS", False)
    )


def harp_tsuduki_xpath_wait_sec() -> float:
    """「つづきを表示」が見えるまでの秒数（一覧が揃った合図。押下はしない）。"""
    return 14.0 if harp_headless_extended_waits() else 5


def harp_facility_list_first_timeout_ms() -> int:
    """施設一覧 span 先頭要素の待ち（ミリ秒）。"""
    return 18_000 if harp_headless_extended_waits() else 5_000


def _ms(wait_time: float) -> int:
    return max(0, int(float(wait_time) * 1000))


def _loc(page: Page, xpath: str):
    return page.locator(f"xpath={xpath}")


def goto_resilient(
    page: Page,
    url: str,
    *,
    max_retries: int = 5,
    delay: float = 1.2,
    timeout: int = 90_000,
    fast: bool = False,
):
    """net::ERR_ABORTED など遷移失敗をリトライする。wait_until は試行ごとに切り替える。

    fast=True のときはヘッドレス時のリトライ・timeout 増幅を行わない（ログイン画面など）。
    """
    if harp_headless_extended_waits() and not fast:
        max_retries = max(max_retries, 10)
        delay = max(delay, 2.0)
        timeout = max(timeout, 120_000)
    dom_after_commit = 12_000 if fast else 60_000
    wait_modes = ("load", "domcontentloaded", "commit")
    for attempt in range(max_retries):
        mode = wait_modes[attempt % len(wait_modes)]
        try:
            page.goto(url, wait_until=mode, timeout=timeout)
            if mode == "commit":
                page.wait_for_load_state(
                    "domcontentloaded", timeout=dom_after_commit
                )
            return
        except Exception as e:
            if attempt + 1 >= max_retries:
                raise
            info(f"ページ遷移を再試行します ({attempt + 1}/{max_retries}) wait={mode}: {e}")
            time.sleep(delay)


# ---------------------------
# ログイン情報の使用index取得
# ---------------------------
def define_login_info(sports):
    with open(config.INDEX_TEXT.format(sports=sports), "r", encoding="UTF-8") as file:
        index = file.readline().strip()
        return int(index)


# ---------------------------
# 配列からIDとPWを返す
# ---------------------------
def get_id_pw(login_info, sports):
    index = define_login_info(sports)
    if index > len(login_info) - 1:
        index = 0
    return login_info[index]["id"], login_info[index]["pw"]


# ---------------------------
# ログイン情報の使用index上書き
# ---------------------------
def overwrite_index_txt(login_info, sports):
    index = define_login_info(sports)
    index += 1
    if index > len(login_info) - 1:
        index = 0
    with open(config.INDEX_TEXT.format(sports=sports), "w", encoding="UTF-8") as file:
        file.write(str(index) + "\n")


# ---------------------------
# 利用可能を削除
# ---------------------------
def del_suffix(title_attribute):
    suffix = "利用可能"
    if title_attribute.endswith(suffix):
        title_attribute = title_attribute[: -len(suffix)]
    return title_attribute


# -------------------------------------------
# XPATHフィールドの存在チェック 存在=True
# -------------------------------------------
def exist_xpath(page: Page, xpath: str, wait_time: float) -> bool:
    try:
        _loc(page, xpath).first.wait_for(state="visible", timeout=_ms(wait_time))
        return True
    except PlaywrightTimeoutError:
        debug("NOT EXIST xpath:", xpath)
        return False


# -------------------------------------------
# 利用可能存在チェック
# -------------------------------------------
def exist_available(page: Page):
    # 空きは button、不可は同名 class の span（title に 空きなし）
    loc = page.locator(
        'button.AvailabilityFrameSet_frame_content[title*="利用可能"]'
    )
    try:
        loc.first.wait_for(state="attached", timeout=8_000)
        return True
    except PlaywrightTimeoutError:
        return False


# -------------------------------------------
# 支払方法ボタン存在チェック
# -------------------------------------------
def exist_payment_method(page: Page):
    return exist_xpath(page, '//span[contains(text(),"支払方法へ")]', 4)


# -------------------------------------------
# 申込確定ボタン存在チェック
# -------------------------------------------
def exist_apply(page: Page):
    return exist_xpath(page, '//span[contains(text(),"申込確定")]', 10)


# -------------------------------------------
# 予約完了存在チェック
# -------------------------------------------
def exist_complete(page: Page):
    return exist_xpath(
        page, '//div[@role="alert"]//strong[text()="予約申込が完了しました。"]', 10
    )


# ---------------------------
# XPATHボタンを押下
# ---------------------------
def click_xpath_button(
    page: Page, wait_time: float, xpath: str, webhook_url, facility_info, attribute
):
    try:
        _loc(page, xpath).first.click(timeout=_ms(wait_time))
        return True
    except PlaywrightTimeoutError:
        if webhook_url:
            fail(facility_info, f"[ {attribute} ]", webhook_url=webhook_url)
        return False


def _quick_click_label(page: Page, label: str, budget_ms: int) -> bool:
    """予約ウィザードで繰り返すラベル用。多段 base_click より先に少数候補だけ試す。"""
    t = label.strip()
    if not t:
        return False
    esc = re.escape(t)
    sub = re.compile(esc)
    locators = [
        page.get_by_role("button", name=sub),
        page.get_by_role("link", name=sub),
        page.locator("button.v-btn").filter(has_text=sub),
        page.locator("button, [role='button']").filter(has_text=sub),
    ]
    probe = min(900, max(350, budget_ms // 6))
    action = min(budget_ms, 4_500)
    for loc in locators:
        try:
            el = loc.first
            el.wait_for(state="attached", timeout=probe)
        except PlaywrightTimeoutError:
            continue
        try:
            try:
                el.wait_for(state="visible", timeout=min(action, 2_800))
            except PlaywrightTimeoutError:
                pass
            el.scroll_into_view_if_needed()
            for force in (False, True):
                try:
                    el.click(timeout=action, force=force)
                    return True
                except PlaywrightTimeoutError:
                    continue
            el.evaluate(
                """n => {
                const t = n && (n.nodeType === 1 ? n : n.parentElement);
                if (!t) return;
                const c = t.closest("button,[role='button'],a[href]");
                (c || t).click();
            }"""
            )
            return True
        except Exception:
            continue
    return False


def _spa_click_locator_first(el, wait_ms: int) -> bool:
    """attached →（可能なら）visible → scroll → click / force / 祖先 button へ JS click。"""
    el.wait_for(state="attached", timeout=wait_ms)
    try:
        el.wait_for(state="visible", timeout=wait_ms)
    except PlaywrightTimeoutError:
        pass
    el.scroll_into_view_if_needed()
    for force in (False, True):
        try:
            el.click(timeout=wait_ms, force=force)
            return True
        except PlaywrightTimeoutError:
            continue
    try:
        el.evaluate(
            """n => {
            const t = n && (n.nodeType === 1 ? n : n.parentElement);
            if (!t) return;
            const c = t.closest("button,[role='button'],a[href]");
            (c || t).click();
        }"""
        )
        return True
    except Exception:
        return False


def base_click_text_button(
    page: Page, text: str, webhook_url=None, facility_info=None, wait_time: float = 2
) -> bool:
    """ラベル付きコントロール押下（Vue / Vuetify の SPA 向け）。

    旧: span の text() 一発 → 動的描画・v-btn 構造で取りこぼしやすい。
    accessible name / button 要素 / span フォールバックの順で試す。
    """
    t = text.strip()
    if not t:
        return False
    wait_ms = max(_ms(wait_time), 800)
    # ラベルに正規表現メタ文字が混ざっても安全に
    esc = re.escape(t)
    name_exact = re.compile(rf"^\s*{esc}\s*$", re.UNICODE)
    name_sub = re.compile(esc, re.UNICODE)

    locators = [
        page.get_by_role("button", name=name_exact),
        page.get_by_role("link", name=name_exact),
        page.get_by_role("button", name=name_sub),
        page.locator("button.v-btn, a.v-btn").filter(has_text=name_sub),
        page.locator("button, [role='button']").filter(has_text=name_sub),
        _loc(page, f'//button[.//span[contains(normalize-space(.),"{t}")]]'),
        _loc(page, f'//a[@role="button"][.//span[contains(normalize-space(.),"{t}")]]'),
        _loc(page, f'//span[contains(normalize-space(.),"{t}")]'),
        _loc(page, f'//span[contains(text(),"{t}")]'),
    ]

    # 候補の走査は短く（誤マッチの locator で 12s×N にならないようにする）
    probe_ms = min(2_800, max(700, wait_ms // 8))
    for loc in locators:
        try:
            loc.first.wait_for(state="attached", timeout=probe_ms)
        except PlaywrightTimeoutError:
            continue
        try:
            if _spa_click_locator_first(loc.first, wait_ms):
                return True
        except Exception:
            continue

    if webhook_url:
        fail(facility_info or "", f"[ {text} ]", webhook_url=webhook_url)
    return False


# ---------------------------
# キャンセルボタンを押下 (復元しない)
# ---------------------------
def click_cancel_button(page: Page):
    if not _quick_click_label(page, "キャンセル", 3_200):
        base_click_text_button(page, "キャンセル", wait_time=1.2)


# ---------------------------
# スキップボタンを押下
# ---------------------------
def click_skip_button(page: Page):
    if not _quick_click_label(page, "スキップ", 2_800):
        base_click_text_button(page, "スキップ", wait_time=1.2)


# ---------------------------
# "〇"を押下
# ---------------------------
def click_available_button(page: Page, webhook_url, facility_info):
    """空き枠の button を押す。

    利用可能は <button class="AvailabilityFrameSet_frame_content" title="...利用可能">、
    空きなしは <span class="AvailabilityFrameSet_frame_content"> のため button + title で区別する。
    visible 判定が厳しい場合があるので force / JS click にフォールバックする。
    """
    # 日付画面は描画が揃えば数秒以内が多い。失敗時は force / JS で挽回
    wait_ms = 9_000 if harp_headless_extended_waits() else 6_500
    slot = page.locator(
        'button.AvailabilityFrameSet_frame_content[title*="利用可能"]'
    )
    try:
        page.locator("table.AvailabilityFrames_gridTable").wait_for(
            state="visible", timeout=min(3_500, wait_ms)
        )
    except PlaywrightTimeoutError:
        pass

    for force in (False, True):
        try:
            slot.first.wait_for(state="attached", timeout=wait_ms)
            if not force:
                slot.first.wait_for(
                    state="visible", timeout=min(wait_ms, 4_500)
                )
            slot.first.scroll_into_view_if_needed()
            slot.first.click(timeout=min(wait_ms, 6_000), force=force)
            return True
        except PlaywrightTimeoutError:
            continue

    try:
        slot.first.wait_for(state="attached", timeout=4_000)
        slot.first.evaluate("el => el.click()")
        return True
    except Exception:
        pass

    if webhook_url:
        fail(facility_info, "[ 〇 ]", webhook_url=webhook_url)
    return False


# ---------------------------
# 確認を押下
# ---------------------------
def click_confirm_button(page: Page, webhook_url, facility_info):
    ms = 6_500 if harp_headless_extended_waits() else 5_000
    if _quick_click_label(page, "確認", ms):
        return True
    return base_click_text_button(
        page,
        "確認",
        webhook_url=webhook_url,
        facility_info=facility_info,
        wait_time=max(3.5, ms / 1000.0),
    )


# ---------------------------
# 予約申込を押下
# ---------------------------
def click_reserve_button(page: Page, webhook_url, facility_info):
    ms = 9_000 if harp_headless_extended_waits() else 7_000
    if _quick_click_label(page, "予約申込", ms):
        return True
    return base_click_text_button(
        page,
        "予約申込",
        webhook_url=webhook_url,
        facility_info=facility_info,
        wait_time=max(4.5, ms / 1000.0),
    )


# ---------------------------
# 支払方法を押下
# ---------------------------
def click_payment_method_button(page: Page, webhook_url, facility_info):
    ms = 8_000 if harp_headless_extended_waits() else 6_000
    if _quick_click_label(page, "支払方法へ", ms):
        return True
    return base_click_text_button(
        page,
        "支払方法へ",
        webhook_url=webhook_url,
        facility_info=facility_info,
        wait_time=max(4.0, ms / 1000.0),
    )


# ---------------------------
# 申込確定押下
# ---------------------------
def click_apply_button(page: Page, webhook_url, facility_info):
    ms = 8_000 if harp_headless_extended_waits() else 6_000
    if _quick_click_label(page, "申込確定", ms):
        return True
    return base_click_text_button(
        page,
        "申込確定",
        webhook_url=webhook_url,
        facility_info=facility_info,
        wait_time=max(4.0, ms / 1000.0),
    )


# -------------------------------------------------
# INPUT or CHECKBOX (CALM DOWN)
# --------------------------------------------------
def input_xpath_field(
    page: Page,
    wait_time: float,
    xpath: str,
    value: str,
    *,
    assume_present: bool = False,
    after_click_sleep: float = 0.12,
    after_fill_sleep: float = 0.22,
):
    try:
        loc = _loc(page, xpath).first
        # probe 済みのチェックボックスはここで再度長待ちしない
        if not (assume_present and not value):
            ready_state = "visible" if value else "attached"
            loc.wait_for(state=ready_state, timeout=_ms(wait_time))
        if value:
            loc.scroll_into_view_if_needed(timeout=4_000)
            time.sleep(after_click_sleep)
            loc.click(timeout=_ms(min(wait_time, 10)))
            loc.fill(value, timeout=_ms(wait_time))
            time.sleep(after_fill_sleep)
        else:
            # チェック: smooth スクロールを避け、表示域へ一瞬で持ってくる（従来どおり JS でクリック）
            loc.evaluate(
                "el => el.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' })"
            )
            loc.evaluate("el => el.click()")
        return True
    except PlaywrightTimeoutError:
        debug(f"Timeout input_xpath_field:{xpath}")
        return False


# ---------------------------
# Incapsulaを排除
# ---------------------------
def fetch_url_with_retry(page: Page, url: str, max_retries=20, delay=2):
    if harp_headless_extended_waits():
        max_retries = max(max_retries, 35)
        delay = max(delay, 3.5)
    for attempt in range(max_retries):
        try:
            goto_resilient(page, url)
            time.sleep(0.5)

            if "Incapsula" in page.content():
                info(
                    f"Incapsulaによってブロックされました。リトライします... (試行回数: {attempt + 1})"
                )
                time.sleep(delay)
            else:
                return page.content()
        except Exception as e:
            error(f"リクエスト中にエラーが発生しました: {e}")
            break

    error("最大リトライ回数に達しました。")
    return None


# ---------------------------
# xpath id input部品
# ---------------------------
def input_xpath_id(
    page: Page,
    number_list,
    info: str,
    field_wait: float = 1.0,
    probe_wait: float = 1.0,
    *,
    after_click_sleep: float = 0.12,
    after_fill_sleep: float = 0.22,
):
    """各 id は probe_wait で素早く存在確認し、無いものはすぐ次へ。"""
    base_xpath = '//*[@id="input-{number}"]'
    for number in number_list:
        xpath = base_xpath.format(number=number)
        loc = _loc(page, xpath).first
        try:
            loc.wait_for(state="attached", timeout=_ms(probe_wait))
        except PlaywrightTimeoutError:
            debug("FALSE input-", number)
            continue
        assume_present = info == ""
        if input_xpath_field(
            page,
            field_wait,
            xpath,
            info,
            assume_present=assume_present,
            after_click_sleep=after_click_sleep,
            after_fill_sleep=after_fill_sleep,
        ):
            return True
        debug("FALSE input-", number)
    return False


# ========================
# soupを出力
# ========================
def get_soup(page: Page):
    return BeautifulSoup(page.content(), "html.parser")


# ========================
# チーム名を出力
# ========================
def get_teamname(page: Page):
    elements = get_soup(page).find_all("strong", class_="text-truncate")
    for e in elements:
        if e.get_text:
            debug(e.get_text(strip=True))
            return True
        else:
            return False


# ========================
# エラーテキストを出力
# ========================
def get_error_text(page: Page):
    error_div = get_soup(page).find("div", class_="error--text")
    if error_div and error_div.find("strong"):
        error_message = error_div.find("strong").text.strip()
    else:
        error_message = "取得できませんでした"
    return error_message


# ========================
# 面と時間を出力
# ========================
def get_side_time(page: Page):
    subtitle = get_soup(page).find("div", class_="v-list-item__subtitle")
    if subtitle:
        text = subtitle.get_text(separator="", strip=True)
        clean_text = " ".join(text.replace("\xa0", " ").split())
        clean_text = clean_text.replace("体育館", "")
        clean_text = re.sub(r"\d{4}/\d{1,2}/\d{1,2}\(.\)", "", clean_text)
        return clean_text
    else:
        return "subtitleが空"


# ---------------------------
# ログイン
# ---------------------------
def login(page: Page, id: str, pw: str):
    harp = "https://yoyaku.harp.lg.jp/sapporo/Login"
    terminal_step("login: start", harp, prefix="STEP")
    # ログインは毎回のため軽量遷移。Incapsula が続くときだけ従来の強いリトライへ。
    page_ok = False
    for attempt in range(4):
        try:
            terminal_step("login: goto attempt", attempt + 1, prefix="STEP")
            goto_resilient(
                page,
                harp,
                fast=True,
                max_retries=3,
                delay=0.55,
                timeout=38_000,
            )
        except Exception as e:
            terminal_step("login: goto failed", repr(e), prefix="STEP")
            error("ログイン画面の遷移に失敗しました", e)
            return False
        time.sleep(0.08)
        try:
            cur_url = page.url
            html = page.content()
        except Exception as e:
            cur_url = "?"
            html = ""
            terminal_step("login: page.url/content error", repr(e), prefix="STEP")
        inc = "Incapsula" in html
        terminal_step(
            "login: after goto url=",
            cur_url,
            "html_len=",
            len(html),
            "Incapsula=",
            inc,
            prefix="STEP",
        )
        if not inc:
            page_ok = True
            break
        info(f"ログイン: Incapsula のため再読込 ({attempt + 1}/4)")
        time.sleep(0.9 + 0.35 * attempt)
    if not page_ok:
        terminal_step("login: falling back fetch_url_with_retry", prefix="STEP")
        html = fetch_url_with_retry(page, harp)
        if not html or "Incapsula" in html:
            terminal_step("login: Incapsula persists after retry", prefix="STEP")
            error("ログイン画面が Incapsula のまま開けませんでした")
            return False
    x_id_list = ["20", "21"]
    x_pw_list = ["24", "25"]
    # サーバー描画が遅いと 0.5s 台では input visible が間に合わない
    _fw, _pw = 2.5, 1.0
    terminal_step(
        "login: input fields field_wait=", _fw, "probe_wait=", _pw, prefix="STEP"
    )
    if not (
        input_xpath_id(
            page,
            x_id_list,
            id,
            field_wait=_fw,
            probe_wait=_pw,
            after_click_sleep=0.08,
            after_fill_sleep=0.12,
        )
        and input_xpath_id(
            page,
            x_pw_list,
            pw,
            field_wait=_fw,
            probe_wait=_pw,
            after_click_sleep=0.08,
            after_fill_sleep=0.12,
        )
    ):
        terminal_step("login: id/pw input failed", prefix="STEP")
        return False
    for num in x_pw_list:
        loc = page.locator(f'xpath=//*[@id="input-{num}"]')
        if loc.count() > 0:
            try:
                loc.first.press("Enter")
                terminal_step("login: success Enter on input-", num, prefix="STEP")
                info("ログイン成功")
                return True
            except PlaywrightTimeoutError:
                continue
    terminal_step("login: Enter できず終了", prefix="STEP")
    return False


# ---------------------------
# ヘッドレスの既定（全スクリプト共通）
# config.PLAYWRIGHT_HEADLESS（サーバー運用は config で切り替え。ローカルは False 推奨）
# ---------------------------
def default_playwright_headless() -> bool:
    return bool(getattr(config, "PLAYWRIGHT_HEADLESS", True))


# ---------------------------
# Chromium 起動オプション（Playwright）
# ---------------------------
def get_playwright_launch_kwargs(headless: bool):
    # ヘッドレスではランダム UA が検知されやすいので固定の Chrome 系 UA に寄せる
    if headless:
        ua = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        viewport = {"width": 1366, "height": 900}
    else:
        ua = UserAgent().random
        viewport = {"width": 960, "height": 1000}
    launch_args = [
        f"--window-size={viewport['width']},{viewport['height']}",
        "--blink-settings=imagesEnabled=false",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-blink-features=AutomationControlled",
    ]
    if headless:
        launch_args.extend(
            [
                "--disable-features=IsolateOrigins,site-per-process",
                "--lang=ja-JP",
            ]
        )
    launch_kwargs = {
        "headless": headless,
        "args": launch_args,
    }
    if bool(getattr(config, "PLAYWRIGHT_USE_SYSTEM_CHROME", False)):
        launch_kwargs["channel"] = "chrome"
    context_kwargs = {
        "user_agent": ua,
        "viewport": viewport,
        "locale": "ja-JP",
    }
    return launch_kwargs, context_kwargs


@contextmanager
def harp_chromium_page(headless: bool | None = None):
    """札幌市施設予約向け Chromium + 1 ページ。with で必ず閉じる。

    headless が None のときは default_playwright_headless()（config.PLAYWRIGHT_HEADLESS）。
    """
    if headless is None:
        headless = default_playwright_headless()
    global _session_headless
    _session_headless = headless
    launch_kwargs, context_kwargs = get_playwright_launch_kwargs(headless=headless)
    terminal_step(
        "browser: launch headless=",
        headless,
        "channel=",
        launch_kwargs.get("channel", "chromium"),
        prefix="STEP",
    )
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        context = browser.new_context(**context_kwargs)
        page = context.new_page()
        try:
            terminal_step("browser: page created", prefix="STEP")
            yield page
        finally:
            terminal_step("browser: closing", prefix="STEP")
            _session_headless = None
            context.close()
            browser.close()
