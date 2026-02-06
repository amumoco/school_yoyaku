import constants
from component import get_id_pw 

def main():
    id, _ = get_id_pw(constants.LOGIN_INFO)
    print(f"NOW: {id}")

if __name__ == "__main__":
    main()
