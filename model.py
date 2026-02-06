class SportsInfo:
    def __init__(self,login_id: str, sports_name: str, sports_id: str, res_webhook_url: str, ope_webhook_url: str, this_month_flg: bool = None):
        self.login_id = login_id
        self.sports_name = sports_name
        self.sports_id = sports_id
        self.res_webhook_url = res_webhook_url
        self.ope_webhook_url = ope_webhook_url        
        self.this_month_flg = this_month_flg

class SchoolInfo:
    def __init__(self,school_id: str, school_name: str):
        self.school_id = school_id
        self.school_name = school_name

class ReserveInfo:
    def __init__(self,sports_info: SportsInfo, school_info: SchoolInfo, date: str, facility_info: str, time: str = None, side: str = None):
        self.sports_info = sports_info
        self.school_info = school_info
        self.date = date
        self.facility_info = facility_info
        self.time = time
        self.side = side
        
