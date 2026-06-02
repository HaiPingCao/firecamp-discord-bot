from utils.music_core import *
from utils.parser import *


# link:str = "https://www.youtube.com/watch?v=d9qGcB36seI&list=RDd9qGcB36seI&start_radio=1&pp=0gcJCV8EOCosWNin"
link:str = "https://www.youtube.com/watch?v=s6SRW_xcGYY&list=RDd9qGcB36seI&index=2"
# link:str = "https://www.youtube.com/watch?v=2TBTJL46rg8"
# link:str = "https://www.youtube.com/playlist?list=PLKXe1HzhulvM7IuvwKMp_odaqg7VjFvJ5"
# ms_info = Info(url = link)
# print(ms_info)

parse = link_parser(link)
link_type = link_parser(link)
index = 2

print(parse)


def CheckFOP(parsed_dic):
    '''Check if the first of the playlist'''
    if parsed_dic[1].get("start_radio"):
        return "start_radio"
    else:
        return "index"

if link_type == "NP": # No playlist
    print("Single video")
elif link_type == "RD": # Radio playlist
    # try:
    #     sequence = (parse[1].get("start_radio"))[0]
    # except TypeError:
    #     sequence = (parse[1].get("index"))[0]
    v = (parse[1].get("v"))[0]
    list_id = (parse[1].get("list"))[0]
    fop = CheckFOP(parse)

    pl_url = "https://www.youtube.com/watch?" + f"v={v}&list={list_id}&{fop}={index}"
    print(pl_url)
# elif link_type == "UL": # User created playlist
#     print("User created playlist")
# elif link_type == "NL": # Not a yt link
#     print("Not a yt link")