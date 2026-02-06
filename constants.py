from collections import defaultdict

SPORTS_SETTINGS = defaultdict(dict)

COMMON_EXCLUDED_DATES = [
        "2月6日",
        "2月11日",
        "2月15日",
]
# バスケ
SPORTS_SETTINGS["basket"]["excluded_dates"] = [
        "2月5日",
        "2月18日",
]
# バスケ２
SPORTS_SETTINGS["basket2"]["excluded_dates"] = (
    SPORTS_SETTINGS["basket"]["excluded_dates"]
    + [
        #"2月12日",
    ]
)
# バレー
SPORTS_SETTINGS["volley"]["excluded_dates"] = [
        "2月14日",
        #"1月28日",
]                                          
# フットサル
SPORTS_SETTINGS["futsal"]["excluded_dates"] = [
        "2月5日",
        #"1月12日", 
]  

# バスケ
SPORTS_SETTINGS["basket"]["login_info"] = [ 
    #{"id": "00161659", "pw": "pupululuno1"},
    #{"id": "00161923", "pw": "pupululuno1"},
    {"id": "00158360", "pw": "pupululuno1"},
]                                           
SPORTS_SETTINGS["basket2"]["login_info"] = [ 
    #{"id": "00161659", "pw": "pupululuno1"},
    {"id": "00161923", "pw": "pupululuno1"},
    #{"id": "00156586", "pw": "pupululuno1"},
]                                            
SPORTS_SETTINGS["basket3"]["login_info"] = [ 
    #{"id": "00161659", "pw": "pupululuno1"},
    #{"id": "00161923", "pw": "pupululuno1"},
    #{"id": "00156586", "pw": "pupululuno1"},
    {"id": "00158360", "pw": "pupululuno1"},
]                                            
# バレー
SPORTS_SETTINGS["volley"]["login_info"] = [ 
    #{"id": "00161659", "pw": "pupululuno1"},
    #{"id": "00160864", "pw": "pupululuno1"},
    #{"id": "00154950", "pw": "kazuma-1224"},
    #{"id": "00162379", "pw": "pupululuno1"},
    {"id": "00156075", "pw": "pupululuno1"},
]                                           
SPORTS_SETTINGS["volley2"]["login_info"] = [ 
    #{"id": "00160864", "pw": "pupululuno1"},
    #{"id": "00156075", "pw": "pupululuno1"},
]
# フットサル
SPORTS_SETTINGS["futsal"]["login_info"] = [ 
    {"id": "00162379", "pw": "pupululuno1"},
    #{"id": "00154950", "pw": "kazuma-1224"},
    #{"id": "00156075", "pw": "pupululuno1"},
]

# 6つで限界？
IDPW = [
    {"id": "00154950", "pw": "kazuma-1224", "name": "本気"},
    {"id": "00156586", "pw": "pupululuno1", "name": "EAST APPLE"},
    {"id": "00156075", "pw": "pupululuno1", "name": "SOUTH BERRY"},
    {"id": "00158360", "pw": "pupululuno1", "name": "WEST PEAR"},
    #{"id": "00159301", "pw": "pupululuno1", "name": "A-STYLE"},
    #{"id": "00159973", "pw": "pupululuno1", "name": "B-STYLE"},
    #{"id": "00160864", "pw": "pupululuno1", "name": "C-STYLE"},
    #{"id": "00161659", "pw": "pupululuno1", "name": "NTH PAIN"},
    {"id": "00161923", "pw": "pupululuno1", "name": "ビゴーズ"},
    {"id": "00162379", "pw": "pupululuno1", "name": "SUPER GALS"},
    #{"id": "00144254", "pw": "potato316@", "name": "青木トイプードルズ"},
    #{"id": "00147975", "pw": "Yu1068", "name": "明太もちチーズ"},
    #{"id": "00127365", "pw": "M800a101", "name": "EARTH MANGO"},
    #{"id": "00143275", "pw": "fuck30", "name": "MURASH SPORTS"},
    #{"id": "00143714", "pw": "abc123def", "name": "富良野ビン"},
        ]
SPORTS_SETTINGS["basket3"]["excluded_dates"] = SPORTS_SETTINGS["basket2"]["excluded_dates"]
SPORTS_SETTINGS["volley2"]["excluded_dates"] = SPORTS_SETTINGS["volley"]["excluded_dates"]
