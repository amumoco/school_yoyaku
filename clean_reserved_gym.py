import re
import config
import utils
from datetime import date, datetime

def main():
    today = date.today()
    text_file = config.COM_RESERVED_TEXT
    outlines = []
    with open(text_file, 'r', encoding="UTF-8") as infile:
        lines = infile.readlines()
        for line in lines:
            match = re.search(r'(\d{1,2})月(\d{1,2})日', line)
            if match:
                month = int(match.group(1))
                day = int(match.group(2))
                date_candidates = date(today.year, month, day)
                #print(date_candidates)
                #print(today)
                if date_candidates >= today:
                    if date_candidates == today:
                        if not "今日" in line:
                            line = line.replace("：" ,"：今日 ")
                    #print(line)
                    outlines.append(line)

    with open(text_file, 'w', encoding="UTF-8") as outfile:
        for outline in outlines:
            outfile.write(outline)

if __name__ == "__main__":
    main()
