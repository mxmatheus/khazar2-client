import uiScriptLocale

ROOT_PATH = "d:/ymir work/ui/game/portable_biologist/"

WIDTH = 324
HEIGHT = 286

window = {
	"name" : "PortableBiologistWindow",
	
	"x" : 0,
	"y" : 0,
	
	"style" : ("movable", "float",),

	"width" : WIDTH,
	"height" : HEIGHT,

	"children" :
	(
		{
			"name" : "Board",
			"type" : "board",
			"style" : ("attach", "ltr"),

			"x" : 0,
			"y" : 0,

			"width" : WIDTH,
			"height" : HEIGHT,

			"children" :
			(
				## Title
				{
					"name" : "TitleBar",
					"type" : "titlebar",
					"style" : ("attach",),

					"x" : 8,
					"y" : 7,

					"width" : WIDTH - 15,

					"children" :
					(
						{
							"name" : "TitleName",
							"type" : "text",

							"x" : 77,
							"y" : 3,

							"text" : uiScriptLocale.PORTABLE_BIOLOGIST_TITLE,
							"text_horizontal_align" : "center"
						},
					),
				},
				## Biologist Image
				{
					"name" : "BiologistImg",
					"type" : "image",
					"style" : ("attach",),

					"x" : 7,
					"y" : 31,

					"image" : ROOT_PATH + "biologist_bg.sub",
					"children" :
					(
						## Delivery ThinBoard
						{
							"name" : "DeliveryThinboard",
							"type" : "thinboard",

							"x" : 152,
							"y" : 8,

							"width" : 152,
							"height" : 102,

							"children" : (
								## Delivery Item Name
								{
									"name" : "DeliveryItemName",
									"type" : "text",

									"x" : 76,
									"y" : 15,
									"text_horizontal_align" : "center",

									"text" : "",
								},
								## Delivery Item Icon
								{
									"name" : "DeliveryItemSlot",
									"type" : "slot",

									"x" : 18,
									"y" : 48,

									"width" : 32,
									"height" : 32,

									"image" : ROOT_PATH + "item_bg.sub",

									"slot" : (
										{ "index" : 0, "x" : 0, "y" : 0, "width" : 32, "height" : 32 },
									),
								},
								## Delivered Count Box
								{
									"name" : "DeliveredCountBox",
									"type" : "image",
									"style" : ("attach",),

									"x" : 70,
									"y" : 40,

									"image" : ROOT_PATH + "text_container.sub",
									"children" :
									(
										{
											"name" : "DeliveredCountText", "type" : "text", "x" : 30, "y" : 2,
											"text_horizontal_align" : "center", "text" : "0/0",
										},
									),
								},
								## Delivered Time Box
								{
									"name" : "DeliveredTimeBox",
									"type" : "image",
									"style" : ("attach",),

									"x" : 70,
									"y" : 71,

									"image" : ROOT_PATH + "text_container.sub",
									"children" :
									(
										{
											"name" : "DeliveredTimeText", "type" : "text", "x" : 30, "y" : 2,
											"text_horizontal_align" : "center", "text" : "00:00:00",
										},
									),
								},
							),
						},
					),
				},
				## Enable Chance Potion Button
				{
					"name" : "EnableChanceButton",
					"type" : "button",

					"x" : 28,
					"y" : 171,

					"default_image" : ROOT_PATH + "check_normal.sub",
					"over_image" : ROOT_PATH + "check_hover.sub",
					"down_image" : ROOT_PATH + "check_down.sub",
				},
				## Chance Potion Slot
				{
					"name" : "ChanceItemSlot",
					"type" : "slot",

					"x" : 53,
					"y" : 164,

					"width" : 32,
					"height" : 32,

					"image" : ROOT_PATH + "item_bg.sub",

					"slot" : (
						{ "index" : 0, "x" : 0, "y" : 0, "width" : 32, "height" : 32 },
					),
				},
				## Enable Timer Potion Button
				{
					"name" : "EnableTimerButton",
					"type" : "button",

					"x" : 97,
					"y" : 171,

					"default_image" : ROOT_PATH + "check_normal.sub",
					"over_image" : ROOT_PATH + "check_hover.sub",
					"down_image" : ROOT_PATH + "check_down.sub",
				},
				## Timer Potion Slot
				{
					"name" : "TimerItemSlot",
					"type" : "slot",

					"x" : 122,
					"y" : 164,

					"width" : 32,
					"height" : 32,

					"image" : ROOT_PATH + "item_bg.sub",

					"slot" : (
						{ "index" : 0, "x" : 0, "y" : 0, "width" : 32, "height" : 32 },
					),
				},
				## Submit/Claim Button
				{
					"name" : "SubmitButton",
					"type" : "button",

					"x" : 174,
					"y" : 170,

					"default_image" : ROOT_PATH + "reward_normal.sub",
					"over_image" : ROOT_PATH + "reward_hover.sub",
					"down_image" : ROOT_PATH + "reward_down.sub",
					
					"children" :
					(
						{
							"name" : "SubmitText",
							"type" : "text",

							"x" : 0,
							"y" : 2,
							"horizontal_align" : "center",
							"text_horizontal_align" : "center",
							"fontname" : "Verdana:13",

							"text" : "",
							"outline" : 1,
						},
					),
				},
				## Reward ThinBoard Circle
				{
					"name" : "RewardThinboard",
					"type" : "thinboard_circle",

					"x" : 11,
					"y" : 209,

					"width" : WIDTH - 21,
					"height" : HEIGHT - 220,

					"children" : (
						## Reward Title
						{
							"name" : "RewardTitleImg",
							"type" : "image",
							"style" : ("attach",),

							"x" : 0,
							"y" : 0,

							"image" : ROOT_PATH + "bonus_title.sub",

							"children" : (
								{
									"name" : "RewardTitleText",
									"type" : "text",

									"x" : 0,
									"y" : 2,
									"horizontal_align" : "center",
									"text_horizontal_align" : "center",

									"text" : uiScriptLocale.PORTABLE_BIOLOGIST_REWARD,
									"fontname" : "Verdana:17",
									"outline" : 1,
								},
							),
						},
						## Reward Text
						{
							"name" : "RewardText",
							"type" : "text",

							"x" : 8,
							"y" : 30,

							"color" : 0xffB0DFB4,
							"text" : "",
						},
						{
							"name" : "RewardText2",
							"type" : "text",

							"x" : 8,
							"y" : 45,

							"color" : 0xffB0DFB4,
							"text" : "",
						},
					),
				},
			),
		},
	)
}
