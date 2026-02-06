import utils
import constants
import component

def get_id_pw(login_info):
    index = component.define_login_info()
    id_to_pw = {entry["id"]: entry["pw"] for entry in constants.IDPW}
    result = [id_to_pw.get(login_id) for login_id in login_info]
    pw = result[index]
    return login_info[index], pw

def main():
    print(get_id_pw(constants.ID_LIST))
    

if __name__ == "__main__":
    main()





