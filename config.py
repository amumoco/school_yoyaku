from pathlib import Path

# リポジトリ直下を基準にする（Windows / Linux どちらでも動く）
_PROJECT_ROOT = Path(__file__).resolve().parent

# Playwright（x_component.harp_chromium_page の既定）
# 本番サーバーでは True が一般的。ローカルで画面を見ながら動かすときは False に変更。
PLAYWRIGHT_HEADLESS = True
# サーバーに Google Chrome が入っている場合 True にすると Incapsula 等が通りやすいことがある
PLAYWRIGHT_USE_SYSTEM_CHROME = True
# ヘッドレス時に「つづきを表示」待ち・goto リトライ等を増やすか。
# False（既定）: サーバーでもローカル(表示)に近い短い待ち＝速い。失敗が増えたら True にする。
PLAYWRIGHT_HEADLESS_EXTENDED_WAITS = False
# True のとき log.terminal_step が stderr に進捗を出す（docker / systemd で追いやすい）
TERMINAL_STEP_LOG = True

BASE_DISCORD = "https://discord.com/api/webhooks/"

SPORTS_SETTINGS = {
    "basket": {
        "sports_id": "69",
        "doukaku_webhook_url":BASE_DISCORD + "1330106490471841834/OUQ0G9joBmK_VSw1epT5AD2yHV-JsWAqZDEFBtJXaZUOLi4ycMOD8v0xEkGiTgndnzc8",
        "webhook_url": BASE_DISCORD + "1247780349669412865/C-1b2_EZb7t4Yf0pan_tTQjGeTETuKVohjuOiGFYsjyDomEkHjgydLqFPUAhOeN71-HN",
        "target_schools":[
            # === S === 神
            "0215", #中島中学校 S
            "0231", #白楊小学校 S
            "0390", #豊平小学校 S
            "0392", #旭小学校 S
            "0396", #中の島小学校 S
            "0406", #八条中学校 S
            "0413", #中の島中学校 S
            "0213", #柏中学校 S
            "0218", #伏見中学校 S
            "0340", #幌東中学校 A
            
            # == A == 妥協
            "0402", #みどり小学校 S
            "0302", #明園中学校 A
            "0242", #北辰中学校 A
            "0404", #平岸高台小学校 A
            "0490", #琴似小学校 A
            "0496", #二十四軒小学校 A
            "0502", #琴似中学校 A
            "0503", #陵北中学校 A
            "0284", #元町小学校 A
            "0283", #北園小学校 A
            "0285", #明園小学校 A
            "0308", #栄町中学校 A
            "0305", #栄南中学校 A
            "0290", #栄東小学校 A
            "0295", #栄町小学校 A
            "0232", #新琴似小学校 A
            "0341", #白石中学校 A
            "0220", #山鼻中学校 A
            "0393", #月寒小学校 A
            "0299", #北栄中学校 A
            "0298", #美香保中学校 A
            "0344", #東白石中学校
            "0282", #栄小学校 A
            "0408", #平岸中学校 A
            "0244", #北陽中学校 A
            "0292", #栄南小学校 A
            "0409", #陵陽中学校 A
            "0474", #真駒内中学校 A
            "0410", #羊丘中学校 A
            "0400", #平岸西小学校 A
            "0399", #東山小学校 A
            "0407", #月寒中学校 A
            "0212", #山鼻南小学校
            "0460", #南小学校 B-
            "0216", #啓明中学校
            "0306", #元町中学校 B
            "0303", #栄中学校 B
            "0343", #柏丘中学校
            "0293", #伏古小学校
            "0281", #札幌小学校
            "0331", #上白石小学校
            "0301", #東栄中学校
            "0294", #開成小学校
            "0286", #本町小学校
            "0470", #藻岩中学校 
            "0310", #丘珠小学校 B-
            "0307", #丘珠中学校 
        ],
    },
    "volley": {
        "sports_id": "70",
        "doukaku_webhook_url":BASE_DISCORD + "1403945766661132368/p2p-unzNHYHRM4jE3hO9i5Jh7iYNZ4c3zYiXQnyUTSu01sQzHcTZXhvXoSkT8gsBGS8m",
        #"doukaku_webhook_url": BASE_DISCORD + "1330106490471841834/OUQ0G9joBmK_VSw1epT5AD2yHV-JsWAqZDEFBtJXaZUOLi4ycMOD8v0xEkGiTgndnzc8",
        "webhook_url": BASE_DISCORD + "1315174358720970824/jiLRx9_k22d6hQfbtytqB2zPJqwRUsqkpV_eYaxOX_IEdrz0pLdw_gzxx9fTa6SjMS2N",
        "target_schools":[
            # === S === 神
            "0203", #山鼻小学校 S
            "0204", #幌西小学校 S
            "0206", #二条小学校 S
            "0215", #中島中学校 S
            "0213", #柏中学校 S
            "0217", #向陵中学校 S
            "0231", #白楊小学校 S
            "0242", #北辰中学校 S
            "0337", #幌東小学校 S
            "0338", #南白石小学校 S
            "0340", #幌東中学校 S
            "0342", #日章中学校 S
            "0390", #豊平小学校 S
            "0393", #月寒小学校 S
            "0396", #中の島小学校 S
            "0402", #みどり小学校 S
            "0404", #平岸高台小学校 S
            "0406", #八条中学校 S
            "0413", #中の島中学校 S
            
            # === A === 妥協
            "0490", #琴似小学校 A
            "0496", #二十四軒小学校 A
            "0502", #琴似中学校 A
            "0503", #陵北中学校 A
            "0409", #陵陽中学校 A
            "0209", #緑丘小学校 A
            "0341", #白石中学校 A
            "0218", #伏見中学校 A
            "0220", #山鼻中学校 A
            "0235", #和光小学校 A
            "0244", #北陽中学校 A
            "0280", #美香保小学校 A
            "0281", #札幌小学校 A
            "0282", #栄小学校 A
            "0283", #北園小学校 A
            "0284", #元町小学校 A
            "0285", #明園小学校 A
            "0290", #栄東小学校 A
            "0295", #栄町小学校 A
            "0298", #美香保中学校 A
            "0299", #北栄中学校 A
            "0302", #明園中学校 A
            "0305", #栄南中学校 A
            "0306", #元町中学校 A
            "0308", #栄町中学校 A
            "0331", #上白石小学校 A
            "0475", #澄川中学校 A
            "0344", #東白石中学校 A
            "0397", #月寒東小学校 A 駐車場狭い？
            "0399", #東山小学校 A
            "0410", #羊丘中学校 A
            "0212", #山鼻南小学校 A
            
            # === B === 車あったらなんとか
            "0506", #発寒中学校 B
            "0504", #八軒中学校 B--
            "0497", #発寒南小学校 B--
            "0500", #山の手南小学校 B--
            "0525", #新発寒小学校 B--
            "0236", #光陽小学校
            "0411", #東月寒中学校 B-
            "0286", #本町小学校 B
            "0232", #新琴似小学校 B--
            "0243", #新琴似中学校 B--
            "0245", #新琴似北中学校 B--
            "0246", #新川中学校 B-- 
            "0247", #光陽中学校 B
            "0400", #平岸西小学校 B
            "0300", #札幌中学校 B
            "0301", #東栄中学校 B
            "0336", #北都小学校 B
            "0343", #柏丘中学校 B
            "0401", #南月寒小学校 B
            "0407", #月寒中学校 B
            "0408", #平岸中学校 B
            "0414", #西岡北中学校 B 
            "0415", #あやめ野中学校 B 
            "0416", #しらかば台小学校 B 
            "0491", #山の手小学校 B
            "0346", #北都中学校 B
            "0347", #米里中学校 B
            "0412", #西岡中学校 B-
            "0460", #南小学校 B-
            "0470", #藻岩中学校 B-
            "0476", #真駒内曙中学校 B-
            "0310", #丘珠小学校 B-
            "0219", #宮の森中学校 C
            "0211", #三角山小学校 C
            "0293", #伏古小学校 B
            "0294", #開成小学校 B
            "0297", #伏古北小学校 B
            "0361", #共栄小学校 B
            "0307", #丘珠中学校 C
            "0292", #栄南小学校 B
            "0498", #西小学校 B--
            
            # === C === 車あってもきつそう
            #"0240", #新琴似緑小学校
            #"0249", #屯田中央中学校 C
            #"0233", #屯田小学校 C
            #"0241", #屯田西小学校 C
            #"0366", #信濃中学校 B
            #"0371", #厚別南中学校 B
            #"0296", #栄緑小学校 B
            #"0303", #栄中学校 B
            #"0304", #札苗中学校 C 
            #"0309", #札苗緑小学校 C
            #"0311", #札苗北中学校 C
            #"0257", #屯田北小学校 C
            #"0258", #屯田北中学校 C
            #"0252", #あいの里東中学校 C
            #"0365", #厚別東小学校 C
            #"0367", #もみじ台中学校 C 
            #"0369", #青葉中学校 C
            #"0370", #厚別中学校 C
            #"0372", #上野幌中学校 C
            #"0373", #厚別通小学校 C
            #"0374", #厚別北中学校 C
            #"0255", #上篠路中学校 C
            #"0259", #篠路西小学校 C
            #"0256", #篠路西中学校 C
            #"0248", #太平中学校 C
            #"0253", #あいの里東小学校 C
            #"0254", #百合が原小学校 C
            #"0250", #新川西中学校 C
            #"0431", #平岡南小学校 C
            #"0432", #平岡中央小学校 C
            #"0434", #北野中学校 C
            #"0435", #平岡中学校 C
            #"0436", #北野台中学校 C
            #"0438", #平岡緑中学校 C
            #"0439", #平岡公園小学校 C
            #"0437", #真栄中学校 C
            #"0440", #美しが丘緑小学校 C
            #"0441", #平岡中央中学校 C
            #"0473", #常盤中学校 C
            #"0477", #藤野中学校 C
            #"0478", #南が丘中学校 C
            #"0479", #藤の沢小学校 C
            #"0493", #手稲宮丘小学校 C
            #"0505", #手稲東中学校 C
            #"0508", #西野中学校 C
            #"0510", #宮の丘中学校 C
            #"0511", #福井野中学校 C
            #"0520", #手稲中央小学校 C
            #"0522", #手稲山口小学校 C
            #"0523", #富丘小学校 C
            #"0527", #手稲中学校 C
            #"0528", #稲陵中学校 C
            #"0529", #前田中学校 C
            #"0530", #稲積中学校 C
            #"0531", #前田北中学校 C
            #"0533", #星置中学校 C
            #"0534", #新陵中学校 C
            
            # === F ===
            #"0230", #北九条小学校 A
            #"0214", #中央中学校
            #"0501", #八軒北小学校 駐車場が少ない
            #"0499", #八軒西小学校 冬季は駐車場が少ない
            #"0495", #八軒小学校 
            #"0208", #日新小学校 S
            #"0391", #東園小学校 駐車場なし
            #"0210", #伏見小学校 駐車場なし
            #"0287", #栄西小学校 B
            #"0345", #北白石中学校 B
            #"0289", #元町北小学校 A

        ],
    },
    "futsal": {
        "sports_id": "68",
        "doukaku_webhook_url":BASE_DISCORD + "1457188934000840931/LdKkj19PBARJXV4PJfo_ARIojF0L7RzLbazqtl2QJHP7R4_a601ALcnMp7H23p_y7nqT",
        "webhook_url": BASE_DISCORD + "1457189140893401089/aZTHC5szBmT4ZgNvmbO6SLSWN-T_u9p3fxLUfxWuJr4ivdIhFyKYlxF8pjRJkQ3FsQDJ",
        "target_schools":[
            "0218", #伏見中学校
            "0219", #宮の森中学校
            "0232", #新琴似小学校
            "0302", #明園中学校
            "0341", #白石中学校
            #"0393", #月寒小学校
            "0406", #八条中学校
            "0407", #月寒中学校
            "0408", #平岸中学校
            "0409", #陵陽中学校
            "0474", #真駒内中学校
            "0490", #琴似小学校
            #"0493", #手稲宮丘小学校
            
            #"0240", #新琴似緑小学校
            #"0336", #北都小学校
            #"0347", #米里中学校
            #"0477", #藤野中学校
            #"0472", #簾舞中学校
            #"0522", #手稲山口小学校
            #"0531", #前田北中学校
            #"0534", #新陵中学校
        ],
    },
}
SPORTS_SETTINGS["basket2"] = {
    **SPORTS_SETTINGS["basket"],
    "doukaku_webhook_url":BASE_DISCORD + "1427186510050099271/SNOdQsLd38AHU-QVN3tjfohhmTOyOZDfOnJ8UT9Mbf6XiQvQBd-2Fv0Tjn8plLbRKJtu",
    "webhook_url": BASE_DISCORD + "1427186315992240261/Wtz5fPkdl-kUeQTvdz7RWUR0Sa9BHKijABq-goRjLQWf-iD_Skt3oNJvPwtpWYqLy0IR",
    }
SPORTS_SETTINGS["basket2"]["target_schools"] = (
    SPORTS_SETTINGS["basket"]["target_schools"]  
            + [
                # === B === 車無いときつい
                "0475", #澄川中学校 A
                "0288", #栄北小学校 B
                "0506", #発寒中学校 A
                "0497", #発寒南小学校 A
                "0371", #厚別南中学校
                "0336", #北都小学校
                "0258", #屯田北中学校
                "0366", #信濃中学校
                "0415", #あやめ野中学校
                "0247", #光陽中学校
                "0411", #東月寒中学校
                "0525", #新発寒小学校 B
                "0412", #西岡中学校 B-
                "0414", #西岡北中学校 B-
                "0347", #米里中学校 B-
                "0476", #真駒内曙中学校 B-
                "0491", #山の手小学校 B--
                "0498", #西小学校 B--
                "0500", #山の手南小学校 B--
                "0219", #宮の森中学校
                "0508", #西野中学校
                "0504", #八軒中学校
                "0246", #新川中学校 C 
                "0250", #新川西中学校 C
                "0245", #新琴似北中学校 C
                "0478", #南が丘中学校 C
                "0311", #札苗北中学校 C
                "0304", #札苗中学校 C
                "0434", #北野中学校 C
                "0510", #宮の丘中学校
                "0511", #福井野中学校
                "0505", #手稲東中学校
                "0534", #新陵中学校
                "0309", #札苗緑小学校 C
                "0240", #新琴似緑小学校
                
                # === 青ちゃん用 ===
                "0251", #篠路中学校
                "0248", #太平中学校 C
                "0255", #上篠路中学校
                "0256", #篠路西中学校
                "0259", #篠路西小学校
                "0236", #光陽小学校
                "0257", #屯田北小学校
                "0233", #屯田小学校
                "0241", #屯田西小学校
                "0372", #上野幌中学校 C
                #"0530", #稲積中学校


                # === C === 車あってもきつい
                
                #"0367", #もみじ台中学校 C
                #"0369", #青葉中学校 C
                #"0374", #厚別北中学校 C
                #"0370", #厚別中学校 C
                #"0435", #平岡中学校 C
                #"0436", #北野台中学校 C
                #"0437", #真栄中学校 C
                #"0438", #平岡緑中学校 C
                #"0441", #平岡中央中学校 C
                #"0527", #手稲中学校
                #"0528", #稲陵中学校
                #"0529", #前田中学校
                #"0531", #前田北中学校
                #"0533", #星置中学校
                #"0361", #共栄小学校 (厚別方面)
                #"0431", #平岡南小学校 C
                #"0365", #厚別東小学校 C
                #"0432", #平岡中央小学校 C
                #"0373", #厚別通小学校 C
                #"0493", #手稲宮丘小学校 C
                #"0522", #手稲山口小学校
                #"0439", #平岡公園小学校 C
                #"0440", #美しが丘緑小学校 C
                #"0523", #富丘小学校
                #"0254", #百合が原小学校
                
                # === D ===
                #"0252", #あいの里東中学校
                #"0253", #あいの里東小学校
                #"0472", #簾舞中学校 C
                #"0473", #常盤中学校             
                #"0479", #藤の沢小学校 C
                
                # === F ===
                #"0501", #八軒北小学校 駐車場が少ない
                #"0495", #八軒小学校 駐車場が少ない
                #"0209", #緑丘小学校 コートが古い、駐車場狭い
                
                # === 自主練用 ===
                "0289", #元町北小学校 駐車場なし
                "0230", #北九条小学校 
                "0214", #中央中学校
                "0337", #幌東小学校  狭すぎる
                
                #"0287", #栄西小学校 駐車場なし
                #"0391", #東園小学校 駐車場なし
                #"0208", #日新小学校 駐車場が少ない
              ]
          )

SPORTS_SETTINGS["volley2"] = {
    **SPORTS_SETTINGS["volley"],
    "doukaku_webhook_url":BASE_DISCORD + "1430888740351508645/epI9iPRMfIO55rIFqisvh7uVxeayk8E1sirFnli7MC-jx7I0GAXvSPRTD6qD7SjL3zLB",
    "webhook_url": BASE_DISCORD + "1430888544448282757/lcoixK6CUZB6hjk8JP-ewGa0HSMFdUf0Fv3TuSePbMtC-9Zfmf1RF8ERGZCT5K6LdagX",
    }
SPORTS_SETTINGS["basket3"] = {
    **SPORTS_SETTINGS["basket2"],
    "doukaku_webhook_url":BASE_DISCORD + "1430896335418298438/JYsBJ85JcLYJHweg-Jq3uULnrCyROiDy7wBDQH8EXLOTcCQlZu-wygpnyKy76IgvpLCl",
    "webhook_url": BASE_DISCORD + "1430896492616351895/BBywXp-Rqo0zvgpTXdfZmJHKaIBEkMpGv9RRPUzN4ZchxmAw-n-lH5DySDnRjlIv59SU",
    }
    
SPECIAL_SCHOOLS = ["中島高校"]
BASE_HARP = "https://yoyaku.harp.lg.jp/sapporo/"
OVERVIEW_URL_FIRST_PART = BASE_HARP + "FacilitySearch/Index?u%5B0%5D={sports_id}"
OVERVIEW_URL_SECOND_PART = "&f%5B{index}%5D=011002_{school_id}"
OVERVIEW_URL_THIRD_PART = "&pt%5B0%5D=1&pt%5B1%5D=2&ud={ud}"
NEO_OVERVIEW_URL_THIRD_PART = "&pt%5B0%5D=1&pt%5B1%5D=2&usd={usd}T00%3A00%3A00&ued={ued}T00%3A00%3A00"
MONTH_URL =  BASE_HARP + "FacilityAvailability/Index/011002/{facility_number}?rc=050&u%5B0%5D={sports_id}&pt%5B0%5D=1&pt%5B1%5D=2&ptn=1&d={ud}"
DATE_URL = BASE_HARP + "FacilityAvailability/Index/011002/{facility_number}?u%5B0%5D={sports_id}&pt%5B0%5D=1&pt%5B1%5D=2&ptn=2&d={d}"
OPE_CONFIRM_WEBHOOK_URL = BASE_DISCORD + "1330106490471841834/OUQ0G9joBmK_VSw1epT5AD2yHV-JsWAqZDEFBtJXaZUOLi4ycMOD8v0xEkGiTgndnzc8"
RESERVED_TEXT = str(_PROJECT_ROOT / "reserved_gym.txt")
COM_RESERVED_TEXT = str(_PROJECT_ROOT / "com_reserved_gym.txt")
EACH_RESERVED_TEXT = str(_PROJECT_ROOT / "{sports}" / "reserved_gym.txt")
ERROR_NOTICE_WEBHOOK_URL = BASE_DISCORD + "1369981054299148288/ey3PTmhzABm-sQ0rg-MPEl41oYZWX001CJYGmFoF8cUue4hzJhzc0zRmH7_SAGa0O3vc"
INDEX_TEXT = str(_PROJECT_ROOT / "{sports}" / "login_info_index.txt")
