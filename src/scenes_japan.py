"""Storyboard for 《假如日本没有无条件投降》.

Same soundtrack and beat grid as scenes.py: every shot starts and ends on the same second,
so stamps, event cards and monologues land on the same musical hits. Times are absolute
seconds; coordinates are (lon, lat).
"""
from .scenes import normalize  # noqa: F401

TITLE_SMALL = "假 如 日 本"
TITLE_BIG = "没有无条件投降"
TITLE_SUB = "一场成功的政变，让战争多打了七个月"
TITLE_FOOT = "1945  —  1946     ·     架空推演     ·     人物虚构"
DURATION = 226.8

# Phone viewing: every on-screen element is drawn this much larger, subtitles larger still.
UI_ZOOM = 1.35
SUB_SIZE = 34
CITY_LIMIT = 14

HUD_TAG = "W A R   D A T E"


def date_note(cur):
    y, m = int(cur[:4]), int(cur[5:7])
    months = (y - 1945) * 12 + m - 8
    return "原定终战日" if months <= 0 else f"原定终战后第 {months} 个月"


FACTIONS = {
    "JAPAN": ((128, 106, 58), (238, 206, 120)),
    "US": ((30, 64, 138), (100, 160, 255)),
    "SU": ((140, 27, 34), (255, 92, 92)),
    "CHINA": ((170, 86, 34), (255, 164, 88)),
    "UK": ((86, 78, 118), (176, 166, 226)),
    "JOINT": ((112, 112, 104), (226, 226, 210)),
    "NEUTRAL": ((38, 42, 50), None),
}
FLAGS = {"US": "us", "JAPAN": "jp", "SU": "su", "CHINA": "badge:中国战区", "UK": "badge:英联邦"}
TERRITORY = []

SOVIET = ["RUS", "UKR", "BLR", "KAZ", "UZB", "TKM", "KGZ", "TJK", "GEO", "ARM", "AZE", "MDA",
          "LTU", "LVA", "EST"]
COMMONWEALTH = ["GBR", "IND", "PAK", "BGD", "MMR", "LKA", "MYS", "SGP", "BRN", "AUS", "NZL", "CAN"]
JP = [f"JP-{k:02d}" for k in range(2, 48)] + ["HKD_N", "HKD_S", "KARAFUTO", "KURILS"]

INITIAL = {**{c: "SU" for c in SOVIET}, "MNG": "SU",
           **{c: "UK" for c in COMMONWEALTH},
           "USA": "US", "PHL": "US", "CHN": "CHINA",
           **{c: "JAPAN" for c in JP}, "JP-47": "US"}

# Rumoi–Kushiro line: the northern half of Hokkaido Stalin asked for in August 1945.
HOKKAIDO_NORTH = [(139, 44.865), (141.64, 43.94), (144.38, 42.98), (146.5, 42.24), (146.5, 46.5), (139, 46.5)]
NORTH_CHINA = [(109.8, 41.6), (115.5, 41.5), (117.5, 40.3), (119.8, 39.9), (123, 38), (123, 30.5),
               (122.5, 27.5), (120.5, 27.5), (119.5, 29.0), (118.0, 29.5), (116.0, 29.6), (115.0, 29.2),
               (114.0, 28.0), (113.0, 27.0), (112.6, 26.0), (111.5, 25.0), (110.5, 24.6), (110.0, 25.5),
               (111.2, 27.2), (112.0, 28.8), (111.3, 30.3), (112.2, 31.8), (113.5, 33.0), (112.5, 34.3),
               (111.0, 34.8), (110.4, 36.0), (111.0, 37.5), (111.8, 38.6), (111.0, 39.5), (109.8, 40.2)]
HUNAN_BOX = [(110, 24.4), (116.6, 24.4), (116.6, 30.9), (110, 30.9)]
WEST_BOX = [(109, 33), (114.3, 33), (114.3, 42), (109, 42)]

MAP = dict(
    drop=["JPN"],
    regions=[
        dict(admin1_country="JPN"),
        dict(id="HKD_N", admin1=["JP-01"], clip=HOKKAIDO_NORTH),
        dict(id="HKD_S", admin1=["JP-01"], minus=HOKKAIDO_NORTH),
        dict(id="KARAFUTO", parent="RUS", clip=[(141, 45.8), (145, 45.8), (145, 50), (141, 50)]),
        dict(id="KURILS", parent="RUS", clip=[(145.3, 43.2), (157, 43.2), (157, 50.75), (145.3, 50.75)]),
    ],
    skip_regions=["JP-01"],
    overlays=dict(
        MANCHU=dict(src=["CHN"], clip=[(115.5, 41.5), (117.5, 40.3), (119.8, 39.9), (122, 39), (125, 39.5),
                                       (135, 48), (135, 54), (115.5, 54)]),
        NC_HUNAN=dict(src=["CHN"], clip=NORTH_CHINA, minus=[[(0, -10), (180, -10), (180, 24.4), (0, 24.4)],
                                                             [(0, 30.9), (180, 30.9), (180, 60), (0, 60)],
                                                             [(116.6, 0), (180, 0), (180, 60), (116.6, 60)]]),
        NC_WEST=dict(src=["CHN"], clip=NORTH_CHINA, minus=[[(0, -10), (180, -10), (180, 33), (0, 33)],
                                                            [(114.3, 0), (180, 0), (180, 60), (114.3, 60)]]),
        NC_CORE=dict(src=["CHN"], clip=NORTH_CHINA, minus=[HUNAN_BOX, WEST_BOX]),
        GD=dict(src=["CHN"], clip=[(112.3, 24.0), (114.8, 24.3), (116.8, 23.6), (117.3, 23.4), (117.5, 21.0),
                                   (110.0, 20.5), (109.5, 21.3), (111.0, 22.3), (112.0, 23.0)]),
        HAINAN=dict(src=["CHN"], clip=[(108.3, 17.8), (111.4, 17.8), (111.4, 20.3), (108.3, 20.3)]),
        TW=dict(src=["CHN"], clip=[(119, 21.5), (122.5, 21.5), (122.5, 25.6), (119, 25.6)]),
        KOREA_N=dict(src=["KOR", "PRK"], minus=["KR-26", "KR-31", "KR-48"]),
        BUSAN=dict(src=["KR-26", "KR-31", "KR-48"]),
        SEA=dict(src=["VNM", "LAO", "KHM", "MYS", "IDN", "BRN", "SGP", "TLS"]),
        KINKI=dict(src=["JP-24", "JP-25", "JP-26", "JP-27", "JP-28", "JP-29", "JP-30"]),
    ),
)
INITIAL_HATCH = {k: "JAPAN" for k in ["MANCHU", "NC_HUNAN", "NC_WEST", "NC_CORE", "GD", "HAINAN", "TW",
                                      "KOREA_N", "BUSAN", "SEA"]}

TOKYO = (139.69, 35.69)
PALACE = (139.752, 35.685)
ATAGO = (139.749, 35.664)
KOKURA = (130.88, 33.88)
MOSCOW = (37.62, 55.75)
WASHINGTON = (-77.04 + 360, 38.9)
CHONGQING = (106.55, 29.56)
RUMOI = (141.64, 43.94)
SAPPORO = (141.35, 43.06)
KUSHIRO = (144.38, 42.98)
GUANGZHOU = (113.26, 23.13)
CHANGSHA = (112.94, 28.23)
WUHAN = (114.3, 30.59)
NANJING = (118.8, 32.06)
SHANGHAI = (121.47, 31.23)
BEIPING = (116.4, 39.9)
TAIPEI = (121.5, 25.03)

CHARACTERS = {
    "inoue": ("井上健次", "陆军少佐 · 政变派", "JAPAN"),
    "crane": ("罗伯特·克兰", "美军第六集团军参谋", "US"),
    "orlov": ("伊万·奥尔洛夫", "苏军远东第一方面军上校", "SU"),
    "lin": ("林致远", "中国军队营长", "CHINA"),
    "sato": ("佐藤和子", "九州女学生", "JAPAN"),
}

ZONE_SU = ["HKD_N", "HKD_S", "JP-02", "JP-03", "JP-04", "JP-05", "JP-06", "JP-07"]
ZONE_US = [f"JP-{k:02d}" for k in [8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23,
                                     24, 25, 26, 27, 28, 29, 30]]
ZONE_UK = [f"JP-{k:02d}" for k in [31, 32, 33, 34, 35, 40, 41, 42, 43, 44, 45, 46]]
ZONE_CN = ["JP-36", "JP-37", "JP-38", "JP-39"]

SHOTS = [
    dict(kind="title", t=(0, 9), cam=(128, 32, 110)),

    dict(t=(9, 23), chapter=("序章 最后的御前会议", "1945.08  ·  THE LAST CONFERENCE"), date=[(9, "1945.08")],
         cam=(124, 34, 80),
         panel=dict(at=9.6, header="1945 · 日本面前的三条道路", items=[
             ("接受《波茨坦公告》", "无条件投降"),
             ("有条件投降", "保留国体 · 自行撤兵 · 不受占领"),
             ("本土决战", "决号作战 · 一亿玉碎")], pick=2, pick_at=17.6),
         subs=[(9.4, "1945年8月，日本已经输掉了这场战争"),
               (17.4, "真实的历史选了第一条。这一次，有人替它选了第三条")],
         monologue=dict(who="inoue", at=12.2, text="“只要本土还有一个人在战斗，\n就不算战败。”")),

    dict(t=(23, 26.5), chapter=("第一章 宫城之夜", "1945.08.15  ·  THE PALACE COUP"), date=[(23, "1945.08")],
         cam=(139.7, 35.9, 5), flash=(23.2, ["JP-13", "JP-11", "JP-12", "JP-14"]),
         stamp=dict(at=23.15, text="宫城事件", en="THE KYUJO INCIDENT"),
         subs=[(23.3, "8月15日凌晨，叛乱军官搜走了投降诏书的录音盘")]),

    dict(t=(26.5, 30), chapter=("第一章 宫城之夜", "1945.08.15  ·  THE PALACE COUP"), date=[(26.5, "1945.08")],
         cam=(128, 36, 150),
         arcs=[(WASHINGTON, TOKYO, "plane", 26.7), (MOSCOW, TOKYO, "plane", 27.0), (CHONGQING, TOKYO, "plane", 27.3)],
         labels=[("东京", *TOKYO, "city"), ("重庆", *CHONGQING, "city")],
         subs=[(26.6, "正午，全世界都在等的那段广播，没有响起")]),

    dict(t=(30, 36), chapter=("第一章 宫城之夜", "1945.08.15  ·  THE PALACE COUP"), date=[(30, "1945.08")],
         cam=(139.75, 35.68, 0.5), tactical=("皇居 · 爱宕山广播站", "1945.08.15 02:00 · 近卫师团叛乱"),
         units=[("JAPAN", "G1", "近卫第1师团（叛军）", (139.735, 35.695), "inf", 30.5),
                ("JAPAN", "G2", "近卫步兵第2联队", (139.77, 35.69), "inf", 31.0)],
         arrows=[((139.735, 35.69), (139.748, 35.667), "JAPAN", 30.9)],
         labels=[("皇居", *PALACE, "city"), ("广播电台", *ATAGO, "warn")],
         subs=[(30.2, "叛乱军官假传师团命令，近卫部队包围了皇居"), (33.2, "爱宕山的广播电台被切断")]),

    dict(t=(36, 44), chapter=("第一章 宫城之夜", "1945.08.15  ·  THE PALACE COUP"), date=[(36, "1945.08")],
         cam=(139.7, 36.0, 4.2),
         units=[("JAPAN", "12A", "第12方面军", (139.45, 35.95), "inf", 36.3),
                ("JAPAN", "36A", "第36军", (139.3, 36.4), "armor", 36.6),
                ("JAPAN", "TB", "东京湾兵团", (139.85, 35.3), "inf", 36.9),
                ("JAPAN", "VV", "国民义勇队", (140.3, 35.85), "inf", 37.3)],
         labels=[("东京", *TOKYO, "city")],
         subs=[(36.2, "陆军宣布：本土决战，一亿玉碎"), (39.8, "关东的部队开始向东京集结")],
         monologue=dict(who="inoue", at=39.4, text="“录音盘已经烧掉了。\n从今天起，没有人能替我们投降。”")),

    dict(t=(44, 50), chapter=("第一章 宫城之夜", "1945.08.21  ·  KOKURA"), date=[(44, "1945.08")],
         cam=(130.88, 33.86, 1.4), tactical=("小仓", "1945.08.21 11:02 · 第三颗原子弹"),
         arcs=[((131.7, 33.35), KOKURA, "plane", 44.3)],
         nukes=[(KOKURA, 46.0)],
         labels=[("小仓", *KOKURA, "city")],
         subs=[(44.2, "8月21日，第三颗原子弹落在了小仓"), (47.6, "它原本是长崎那天的第一目标")]),

    dict(t=(50, 55), chapter=("第一章 宫城之夜", "1945.08.22  ·  STALIN'S ORDER"), date=[(50, "1945.08")],
         cam=(130, 43, 46),
         arrows=[((127.5, 48.5), (125.6, 44.2), "SU", 50.6), ((133.5, 45.5), (129.8, 43.0), "SU", 51.0)],
         event=dict(at=50.3, title="斯大林的命令", en="STALIN'S ORDER", art="hall",
                    body="既然日本拒绝投降，远东苏军不再停止于任何分界线。",
                    button="前进。", press_at=54.0),
         subs=[(50.2, "莫斯科的回答只有一句话")]),

    dict(t=(55, 61), chapter=("第二章 北方", "1945.08  ·  THE NORTH"), date=[(55, "1945.08")],
         cam=(141.85, 43.85, 1.7), tactical=("留萌 · 北海道西岸", "1945.08.24 · 苏军登陆"),
         changes=[(55.3, {"KARAFUTO": "SU", "KURILS": "SU"})],
         arrows=[((141.15, 44.2), (141.6, 43.96), "SU", 55.8), ((141.2, 43.7), (141.62, 43.9), "SU", 56.4)],
         units=[("SU", "87K", "第87步兵军", (141.85, 44.0), "inf", 57.0),
                ("JAPAN", "7D", "第7师团", (142.25, 43.7), "inf", 57.8)],
         labels=[("留萌", *RUMOI, "city")],
         subs=[(55.2, "苏军拿下千岛群岛，又在北海道西岸的留萌登陆"), (58.4, "日军第7师团仓促北上迎战")]),

    dict(t=(61, 67), chapter=("第二章 北方", "1945.09  ·  THE NORTH"), date=[(61, "1945.09")],
         cam=(128, 41, 34),
         hatch=[(61.4, {"MANCHU": "SU"}), (62.6, {"KOREA_N": "SU"}), (63.4, {"BUSAN": "US"})],
         arrows=[((126.6, 45.5), (125.0, 41.9), "SU", 61.6), ((129.8, 42.4), (126.9, 38.2), "SU", 62.3)],
         labels=[("中国东北", 126.5, 46.5), ("朝鲜半岛", 127.8, 39.6)],
         subs=[(61.3, "关东军全线崩溃，苏军一路南下"), (63.6, "美军只来得及守住釜山一角")]),

    dict(t=(67, 76), chapter=("第二章 北方", "1945.10  ·  HOKKAIDO"), date=[(67, "1945.10")],
         cam=(142.8, 43.5, 7.5),
         changes=[(67.5, {"HKD_N": "SU"})],
         arrows=[((141.9, 44.2), (142.6, 43.55), "SU", 67.7)],
         labels=[("留萌", *RUMOI, "city"), ("钏路", *KUSHIRO, "city"), ("札幌", *SAPPORO, "city")],
         stamp=dict(at=70.85, text="苏军登陆北海道", en="THE HOKKAIDO LANDING"),
         subs=[(67.3, "苏军占领了留萌至钏路一线以北的北海道")],
         monologue=dict(who="orlov", at=72.0, text="“美国人还在海上，\n我们已经在岸上了。”")),

    dict(t=(76, 82), chapter=("第三章 反攻", "1945.09–12  ·  COUNTEROFFENSIVE"), date=[(76, "1945.10")],
         cam=(115, 30, 30),
         panel=dict(at=76.4, header="中国战区 · 秋季反攻", items=[
             ("收复广州", "西江 · 珠江口"),
             ("打通湘桂线", "衡阳 · 长沙 · 武汉"),
             ("收复华北", "敌后战场全面出击")], pick=0, pick_at=78.6),
         hatch=[(79.0, {"GD": None}), (80.3, {"NC_HUNAN": None})],
         pulses=[(GUANGZHOU, 79.0), (CHANGSHA, 79.6), (WUHAN, 80.2)],
         subs=[(76.3, "日本不投降，中国就打下去"), (79.2, "广州、长沙、武汉相继收复")]),

    dict(t=(82, 86), chapter=("第三章 反攻", "1945.12  ·  COUNTEROFFENSIVE"), date=[(82, "1945.12")],
         cam=(115, 33, 30),
         hatch=[(83.0, {"NC_WEST": None})],
         event=dict(at=82.2, title="全面反攻", en="GENERAL COUNTEROFFENSIVE", art="hall",
                    body="正面战场，国民革命军沿西江直取广州；敌后战场，八路军、新四军收复华北、华中大片城镇。",
                    button="收复。", press_at=85.2),
         subs=[(82.2, "两个战场，同时向前")]),

    dict(t=(86, 95), chapter=("第四章 奥林匹克", "1945.11.01  ·  OPERATION OLYMPIC"), date=[(86, "1945.11")],
         cam=(131.3, 31.6, 1.9), tactical=("志布志湾 · 宫崎海岸", "X日 · 1945.11.01 06:00"),
         units=[("US", "3F", "第3舰队", (131.75, 31.3), "naval", 86.3),
                ("US", "I", "第1军", (131.42, 31.86), "inf", 87.6),
                ("US", "XI", "第11军", (131.1, 31.52), "armor", 88.0),
                ("JAPAN", "57A", "第57军", (130.9, 31.8), "inf", 88.6)],
         arrows=[((131.75, 31.15), (131.12, 31.47), "US", 86.6), ((132.0, 31.7), (131.45, 31.92), "US", 87.0)],
         arcs=[((130.75, 31.95), (131.72, 31.33), "kamikaze", 89.6), ((130.8, 32.1), (131.85, 31.45), "kamikaze", 90.6)],
         subs=[(86.3, "11月1日，史上规模最大的两栖登陆在九州南部展开"), (90.2, "数千架特攻机早已藏在山里，等的就是这一天")],
         monologue=dict(who="crane", at=88.3, text="“情报说海滩后面有八万人。\n实际上，是它的好几倍。”")),

    dict(t=(95, 104), chapter=("第四章 奥林匹克", "1945.11  ·  OPERATION OLYMPIC"),
         date=[(95, "1945.11"), (98.3, "1945.12")], cam=(130.8, 32.5, 5.5),
         changes=[(95.5, {"JP-46": "US", "JP-45": "US"}), (98.3, {"JP-43": "US"})],
         labels=[("鹿儿岛", 130.56, 31.6, "city"), ("熊本", 130.74, 32.8, "city")],
         stamp=dict(at=99.85, text="奥林匹克行动", en="OPERATION OLYMPIC"),
         subs=[(95.3, "美军拿下了九州南部，前线停在熊本以北"), (98.2, "代价超过了太平洋战争中的任何一场战役")]),

    dict(t=(104, 116), chapter=("第五章 饥饿", "1945.12  ·  STARVATION"), date=[(104, "1945.12")],
         cam=(136, 36, 17),
         pulses=[((135.2, 34.69), 105.0), ((130.94, 33.96), 105.8), ((139.03, 37.92), 106.6), ((135.5, 34.65), 107.4)],
         arcs=[((143.5, 30.5), TOKYO, "plane", 108.2), ((141.0, 29.5), (135.5, 34.69), "plane", 108.8)],
         labels=[("关门海峡", 130.95, 33.95, "warn")],
         subs=[(104.3, "港口被水雷封死，铁路被炸断"), (109.2, "日本的米，只够吃到春天")]),

    dict(t=(116, 126), chapter=("第五章 饥饿", "1946.01  ·  STARVATION"), date=[(116, "1946.01")],
         cam=(130.72, 33.0, 1.3), tactical=("熊本以北 · 山鹿", "1946.01 · 国民义勇战斗队"),
         units=[("JAPAN", "VV", "国民义勇战斗队", (130.66, 33.1), "inf", 116.4),
                ("JAPAN", "86D", "第86师团", (130.95, 33.15), "inf", 117.0),
                ("US", "XI", "第11军", (130.72, 32.85), "armor", 117.5)],
         monologue=dict(who="sato", at=116.6, text="“老师发给我们的是竹枪。\n可天上来的是B-29。”"),
         event=dict(at=123.2, title="配给中断", en="RATIONS SUSPENDED", art="bank",
                    body="城市的口粮配给全面停止。比战火更早到达每一个村子的，是饥饿。",
                    button="……", press_at=125.4),
         subs=[(116.3, "“一亿玉碎”的口号，最后要由平民来兑现")]),

    dict(t=(126, 140), chapter=("第六章 大陆", "1946.01  ·  THE MAINLAND"), date=[(126, "1946.01")],
         cam=(116, 33, 40),
         pulses=[(NANJING, 126.8), (SHANGHAI, 127.6), (BEIPING, 128.4)],
         hatch=[(137.2, {"NC_CORE": None, "HAINAN": None})],
         labels=[("南京", *NANJING, "city")],
         event=dict(at=131.0, title="南京受降", en="THE NANJING SURRENDER", art="hall",
                    body="中国派遣军不再等待东京的命令，在南京向中国战区单独投降，百余万日军放下武器。",
                    button="受降。", press_at=137.0),
         subs=[(126.3, "日本本土自身难保，派在海外的百万大军成了孤军"), (137.3, "中国的抗战，在南京画上了句号")]),

    dict(t=(140, 145), chapter=("第七章 王冠", "1946.03.01  ·  OPERATION CORONET"), date=[(140, "1946.03")],
         cam=(139.9, 35.6, 3.6),
         arrows=[((139.3, 34.75), (139.35, 35.3), "US", 140.4), ((141.3, 35.25), (140.5, 35.55), "US", 140.9)],
         labels=[("东京", *TOKYO, "city")],
         subs=[(140.2, "1946年3月1日，美军在东京的两侧同时登陆")]),

    dict(t=(145, 156), chapter=("第七章 王冠", "1946.03  ·  OPERATION CORONET"), date=[(145, "1946.03")],
         cam=(139.9, 35.6, 1.7), tactical=("相模湾 · 九十九里浜", "1946.03.05 · 关东平原"),
         units=[("US", "8A", "第8集团军", (139.4, 35.42), "armor", 145.4),
                ("US", "1A", "第1集团军", (140.35, 35.58), "armor", 145.9),
                ("JAPAN", "12A", "第12方面军", (139.75, 35.74), "inf", 146.4)],
         arrows=[((139.42, 35.4), (139.66, 35.64), "US", 150.2), ((140.3, 35.55), (139.85, 35.68), "US", 150.8)],
         changes=[(151.0, {"JP-14": "US", "JP-12": "US"})],
         pulses=[((139.75, 35.69), 147.0)],
         subs=[(145.3, "装甲部队沿着关东平原，向东京合拢"), (151.6, "皇居外，政变派最后的部队开始溃散")],
         monologue=dict(who="inoue", at=149.4, text="“他们说要战到最后一人。\n可最后一人是谁？”")),

    dict(t=(156, 164), chapter=("第七章 王冠", "1946.03.10  ·  THE FINAL RESCRIPT"), date=[(156, "1946.03")],
         cam=(137, 37, 20),
         hatch=[(161.2, {"SEA": None})],
         event=dict(at=156.4, title="最后的诏书", en="THE FINAL RESCRIPT", art="hall",
                    body="天皇再次要求接受投降。这一次，诏书在东京废墟中的临时电台里播了出去。",
                    button="接受。", press_at=159.6),
         stamp=dict(at=160.85, text="无条件投降", en="UNCONDITIONAL SURRENDER"),
         subs=[(156.3, "1946年3月10日"), (161.2, "晚了七个月，日本最终还是无条件投降了")]),

    dict(t=(164, 174), chapter=("第八章 分区", "1946.03  ·  OCCUPATION ZONES"), date=[(164, "1946.03")],
         cam=(137, 37.5, 22),
         changes=[(164.6, {k: "SU" for k in ZONE_SU}), (165.6, {k: "US" for k in ZONE_US}),
                  (166.6, {k: "UK" for k in ZONE_UK}), (167.4, {k: "CHINA" for k in ZONE_CN}),
                  (168.2, {"JP-13": "JOINT"})],
         hatch=[(165.8, {"KINKI": "CHINA"})],
         labels=[("苏联占领区", 141.0, 40.3), ("美国占领区", 138.2, 36.4), ("英联邦占领区", 132.2, 34.75),
                 ("中国占领区", 133.5, 33.55), ("东京 · 四国共管", 139.7, 35.15, "warn")],
         subs=[(164.3, "像德国一样，日本被四个战胜国分区占领")],
         monologue=dict(who="crane", at=166.8, text="“我们打赢了战争。\n现在，要和苏联人分东京。”")),

    dict(t=(174, 181), chapter=("第八章 分区", "1946.03  ·  NEW LINES"), date=[(174, "1946.03")],
         cam=(130, 38, 44),
         hatch=[(174.4, {"TW": None})],
         pulses=[(TAIPEI, 174.6)],
         labels=[("台湾光复", 121.0, 23.6, "warn"), ("库页岛南部 · 千岛群岛", 147.5, 47.5), ("朝鲜半岛", 127.8, 39.6)],
         subs=[(174.3, "战争结束了，但新的分界线才刚刚画下")]),

    dict(t=(181, 190), chapter=("第九章 两个日本", "1946  ·  TWO JAPANS"), date=[(181, "1946.03")],
         cam=(137, 37, 21), music="adagio",
         event=dict(at=182.3, title="东京分区协定", en="THE TOKYO ZONING AGREEMENT", art="hall",
                    body="四国在东京签署分区协定。一条分界线穿过本州，把一个国家分成两半。",
                    button="签字。", press_at=188.0),
         monologue=dict(who="sato", at=183.0, side="left", text="“战争结束那天，\n我们家在苏联区，姑妈在美国区。”"),
         subs=[(181.3, "这场多出来的战争，让数以百万计的人失去了生命")]),

    dict(t=(190, 196), chapter=("第九章 两个日本", "1946  ·  TWO JAPANS"), date=[(190, "1946.03")],
         cam=(137, 37, 21),
         center=dict(at=190.2, text="1946 · 03 · 15", en="THE DAY THE LINE WAS DRAWN")),

    dict(t=(196, 206), chapter=("第九章 两个日本", "1946  ·  TWO JAPANS"), date=[(196, "1946.03")],
         cam=(137, 37, 19),
         center=dict(at=196.2, text="两个日本", en="TWO JAPANS")),

    dict(kind="fates", t=(206, 219), cam=(130, 34, 60),
         chapter=("终章", "EPILOGUE"), date=[(206, "1946.03")],
         question="战争多打了七个月。他们后来怎么样了？",
         fates=[("inoue", "东京陷落时被俘，作为宫城事件主谋之一在远东国际军事法庭受审，判处终身监禁。"),
                ("crane", "从九州回国后退役。晚年写了一本回忆录，书名叫《没有响起的广播》。"),
                ("lin", "参加了收复广州的战役。1946年随中国驻日占领军进驻四国松山，一年后回国教书。"),
                ("sato", "在苏联占领区长大。几十年后，她站在仙台的分界线前，看着检查站被拆除。")]),

    dict(kind="end", t=(219, DURATION), cam=(130, 34, 60),
         lines=["真实历史中，1945年8月15日，裕仁天皇通过广播宣读《终战诏书》。",
                "9月2日，日本签署投降书；9月3日，中国人民抗日战争胜利。"],
         foot="本片为架空推演，人物均为虚构。谨以此片铭记战争中的所有遇难者。地图数据：Natural Earth。"),
]
