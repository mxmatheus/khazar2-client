import uiScriptLocale

ROOT = "d:/ymir work/ui/game/"

Y_ADD_POSITION = 0
window = {
	"name" : "ExpandTaskBar",

	"x" : SCREEN_WIDTH // 2 - 111,
	"y" : SCREEN_HEIGHT - 74,

	"width" : 222,
	"height" : 37,

	"children" :
	(
		{
			"name" : "ExpanedTaskBar_Board",
			"type" : "window",

			"x" : 0,
			"y" : 0,

			"width" : 222,
			"height" : 37,

			"children" :
			(
				{
					"name" : "DragonSoulButton",
					"type" : "button",

					"x" : 0,
					"y" : 0,

					"width" : 37,
					"height" : 37,

					"tooltip_text" : uiScriptLocale.TASKBAR_DISABLE,
							
					"default_image" : "d:/ymir work/ui/dragonsoul/DragonSoul_Button_01.tga",
					"over_image" : "d:/ymir work/ui/dragonsoul/DragonSoul_Button_02.tga",
					"down_image" : "d:/ymir work/ui/dragonsoul/DragonSoul_Button_03.tga",
				},
				{
					"name" : "SwitchbotButton",
					"type" : "button",

					"x" : 37,
					"y" : 0,

					"width" : 37,
					"height" : 37,

					"tooltip_text" : "Efsun Botu (F5)",

					"default_image" : "d:/ymir work/ui/game/expanded_taskbar/switchbot_01.tga",
					"over_image" : "d:/ymir work/ui/game/expanded_taskbar/switchbot_02.tga",
					"down_image" : "d:/ymir work/ui/game/expanded_taskbar/switchbot_03.tga",
				},
				{
					"name" : "BiologistButton",
					"type" : "button",

					"x" : 74,
					"y" : 0,

					"width" : 37,
					"height" : 37,

					"tooltip_text" : "Biyolog (F6)",

					"default_image" : "d:/ymir work/ui/game/expanded_taskbar/biologist_01.tga",
					"over_image" : "d:/ymir work/ui/game/expanded_taskbar/biologist_02.tga",
					"down_image" : "d:/ymir work/ui/game/expanded_taskbar/biologist_03.tga",
				},
				{
					"name" : "OfflineShopButton",
					"type" : "button",

					"x" : 111,
					"y" : 0,

					"width" : 37,
					"height" : 37,

					"tooltip_text" : "Pazar (Y)",

					"default_image" : "d:/ymir work/ui/game/expanded_taskbar/offlineshop_01.tga",
					"over_image" : "d:/ymir work/ui/game/expanded_taskbar/offlineshop_02.tga",
					"down_image" : "d:/ymir work/ui/game/expanded_taskbar/offlineshop_03.tga",
				},
				{
					"name" : "AutoShoutButton",
					"type" : "button",

					"x" : 148,
					"y" : 0,

					"width" : 37,
					"height" : 37,

					"tooltip_text" : "Otomatik Bağırma (F10)",

					"default_image" : "d:/ymir work/ui/game/expanded_taskbar/autoshout_01.tga",
					"over_image" : "d:/ymir work/ui/game/expanded_taskbar/autoshout_02.tga",
					"down_image" : "d:/ymir work/ui/game/expanded_taskbar/autoshout_03.tga",
				},
				{
					"name" : "ServerFirstButton",
					"type" : "button",

					"x" : 185,
					"y" : 0,

					"width" : 37,
					"height" : 37,

					"tooltip_text" : "Sunucu İlkleri (F8)",

					"default_image" : "d:/ymir work/ui/game/expanded_taskbar/serverfirst_01.tga",
					"over_image" : "d:/ymir work/ui/game/expanded_taskbar/serverfirst_02.tga",
					"down_image" : "d:/ymir work/ui/game/expanded_taskbar/serverfirst_03.tga",
				},
			),
		},		
	),
}
