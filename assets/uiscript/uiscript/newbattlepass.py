import localeInfo
import uiScriptLocale
import app
BOARD_WIDTH = 537 + 55
BOARD_HEIGHT = 500

PATH = "battlepass/"

window = {
    "name": "BattlePassWindow",

    "x": 0,
    "y": 0,

    "style": ("movable", "float",),

    "width": BOARD_WIDTH,
    "height": BOARD_HEIGHT,

    "children":
        (
            {
                "name": "board",
                "type": "board",
                "style": ("attach",),

                "x": 0,
                "y": 0,

                "width": BOARD_WIDTH,
                "height": BOARD_HEIGHT,

                "children":
                    (
                        ## Title
                        {
                            "name": "TitleBar",
                            "type": "titlebar",
                            "style": ("attach",),

                            "x": 6,
                            "y": 6,

                            "width": BOARD_WIDTH - 13,
                            "color": "yellow",

                            "children":
                                (
                                    {"name": "TitleName", "type": "text", "x": BOARD_WIDTH // 2, "y": 3,
                                     "text": "Battle Pass", "text_horizontal_align": "center"},
                                ),
                        },

                        ## Scroll Border
                        {
                            "name": "BorderScroll",
                            "type": "thinboard_circle",
                            "x": 295, "y": 32,
                            "width": 20, "height": BOARD_HEIGHT - 42,
                        },
                        ## Missions Border
                        {
                            "name": "BorderMissions", "type": "thinboard_circle",
                            "x": 8, "y": 32,
                            "width": BOARD_HEIGHT + 21 + 45, "height": BOARD_HEIGHT - 42,
                            "children":
                                (
                                    # Log Container
                                    {
                                        "name": "Log_Container",
                                        "type": "listboxex",
                                        "x": 5,
                                        "y": 5,
                                        "width": 290 + 40,
                                        "height": 44 * 10,
                                        "viewcount": 10,
                                    },
                                ),
                        },

                        # Main Board Scroll
                        {
                            "name": "LogScrollBar",
                            "type": "scrollbar",

                            "x": 295+ 13 + 43,
                            "y": 32,
                            "size": BOARD_HEIGHT - 42,
                        },

						{
							"name" : "itembar",
							"type" : "image",
							"x" : 367,
							"y" : 268,
							"image": PATH + "bilgi.png",
						},
						# {
							# "name": "mission_text_10", "type": "text",
							# "x":0, "y": 285,
							# "text": localeInfo.BATTLEPASS_UYARI,
							# "fontsize": "LARGE",
							# "color": 0xFFFFFFFF,
							# "text_horizontal_align" : "center",
							# "horizontal_align" : "center",
						# },

                        ## General Info Border
                        {
                            "name": "BorderInfoGeneral", "type": "text",
                            "x": 320 + 40, "y": BOARD_HEIGHT - 249,
                            "width": 207, "height": BOARD_HEIGHT - 48,
                            "children":
                                (
                                    {
                                        "name": "bgImageMission", "type": "image",
                                        "x": 0-1, "y": -220,
                                        "image": PATH + "mission_big_clean.png",
                                        "children":
                                            (
                                                # {
                                                    # "name": "missionImageTitle", "type": "image",
                                                    # "x": 0, "y": 0,
                                                    # "image": PATH + "title_bar_special.tga",
                                                    # "children":
                                                        # (
                                                            # {
                                                                # "name": "missionTitleText", "type": "text",
                                                                # "x": 100, "y": 4,
                                                                # "text": "Bilgiler",
                                                                # "text_horizontal_align": "center",
                                                                # "text_color": 0xffffeea6,
                                                            # },
                                                        # ),
                                                # },
                                                {
                                                    "name": "mission_image_10", "type": "text",
                                                    "x": 14, "y": 22+20,
                                                    # "image": PATH + "info_bar_title.tga",
                                                    "children":
                                                        (
                                                            {
                                                                "name": "mission_text_10", "type": "text",
                                                                "x": 5, "y": 0,
                                                                "text": "Durum",
                                                                "fontsize": "LARGE",
                                                                "color": 0xFFFEE3AE,
                                                                # "text_horizontal_align" : "center",
                                                                # "horizontal_align" : "center",
                                                            },
                                                        ),
                                                },
                                                {
                                                    "name": "mission_text_0", "type": "text",
                                                    "x": 5+14, "y": 42+20,
                                                    "text": "",
                                                },
                                                {
                                                    "name": "mission_image_20", "type": "text",
                                                    "x": 14, "y": 65+20,
                                                    # "image": PATH + "info_bar_title.tga",
                                                    "children":
                                                        (
                                                            {
                                                                "name": "mission_text_20", "type": "text",
                                                                "x": 5, "y": 0,
                                                                "text": "Gorev Bilgileri",
                                                                "fontsize": "LARGE",
                                                                "color": 0xFFFEE3AE,
                                                                # "text_horizontal_align" : "center",
                                                                # "horizontal_align" : "center",
                                                            },
                                                        ),
                                                },
                                                {
                                                    "name": "mission_text_1", "type": "text",
                                                    "x": 5+14, "y": 85+20,
                                                    "text": "",
                                                },
                                                {
                                                    "name": "mission_image_2", "type": "text",
                                                    "x": 5+14, "y": 101+20,
                                                    # "image": PATH + "info_bar_even.tga",
                                                    "children":
                                                        (
                                                            {
                                                                "name": "mission_text_2", "type": "text",
                                                                "x": 0, "y": 2,
                                                                "text": "",
                                                            },
                                                        ),
                                                },
                                                {
                                                    "name": "mission_text_3", "type": "text",
                                                    "x": 5+14, "y": 124+20,
                                                    "text": "",
                                                },
                                                {
                                                    "name": "mission_image_30", "type": "text",
                                                    "x": 5+14, "y": 149+20,
                                                    # "image": PATH + "info_bar_title.tga",
                                                    "children":
                                                        (
                                                            {
                                                                "name": "mission_text_30", "type": "text",
                                                                "x": 0, "y": 0,
                                                                "text": "Affect Bilgileri",
                                                                "fontsize": "LARGE",
                                                                "color": 0xFFFEE3AE,
                                                                # "text_horizontal_align" : "center",
                                                                # "horizontal_align" : "center",
                                                            },
                                                        ),
                                                },
                                                {
                                                    "name": "mission_text_4", "type": "text",
                                                    "x": 5+14, "y": 169+20,
                                                    "text": "",
                                                },
                                                {
                                                    "name": "mission_image_5", "type": "text",
                                                    "x": 5+14, "y": 185+20,
                                                    # "image": PATH + "info_bar_even.tga",
                                                    "children":
                                                        (
                                                            {
                                                                "name": "mission_text_5", "type": "text",
                                                                "x": 5, "y": 2,
                                                                "text": "",
                                                            },
                                                        ),
                                                },
                                                {
                                                    "name": "mission_text_6", "type": "text",
                                                    "x": 5+14, "y": 205+20,
                                                    "text": "",
                                                },
                                            ),
                                    },
                                ),
                        },

                        # loading image
                        {
                            "name": "RefreshSymbol",
                            "type": "ani_image",

                            "x": 0, "y": 0,
                            "horizontal_align": "center",
                            "vertical_align": "center",

                            "images": (
                                PATH + "loading/loading_image0.dds",
                                PATH + "loading/loading_image1.dds",
                                PATH + "loading/loading_image2.dds",
                                PATH + "loading/loading_image3.dds",
                                PATH + "loading/loading_image4.dds",
                                PATH + "loading/loading_image5.dds",
                                PATH + "loading/loading_image6.dds",
                                PATH + "loading/loading_image7.dds",
                            ),
                        },



                    ),
            },
        ),
}

