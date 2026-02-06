import utils
import calendar
import super_yoyaku as sy

# ========================
# 検索日付を取得
# ========================
def get_ud_usd_ued_26(sports=None):
    year, month, day, _ = utils.get_current()
    usd_year = year
    usd_month = month
    usd_day = day
    ued_month = month
    ued_year, ued_month = sy.check_year_month(year, ued_month)
    if sports:
        usd_year, usd_month, usd_day = sy.check_ex_dates(sy.get_excluded_dates(sports), usd_day) 
    _, last_day = calendar.monthrange(year, ued_month)
    ued = (f"{ued_year}-{ued_month}")
    
    return ued, f"{usd_year}-{usd_month}-{usd_day}", f"{ued}-{last_day}"

if __name__ == "__main__":
    sy.get_ud_usd_ued = get_ud_usd_ued_26
    sy.main()
