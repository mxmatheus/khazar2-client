import uiScriptLocale

WIDTH = 205
HEIGHT = 88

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

							"text" : uiScriptLocale.PORTABLE_BIOLOGIST_REWARD,
						},
					),
				},
				## Choose Reward Text
				{
					"name" : "ChooseRewardText",
					"type" : "text",

					"x" : 0,
					"y" : 35,

					"text" : uiScriptLocale.PORTABLE_BIOLOGIST_CHOOSE,
					"horizontal_align" : "center",
					"text_horizontal_align" : "center"
				},
				## Choose Reward ThinBoard Circle
				{
					"name" : "ChooseRewardThinboard",
					"type" : "thinboard_circle",

					"x" : 10,
					"y" : 52,

					"width" : WIDTH - 22,
					"height" : HEIGHT - 46,

					"children" : (
						##rewards go there
					),
				},
			),
		},
	)
}