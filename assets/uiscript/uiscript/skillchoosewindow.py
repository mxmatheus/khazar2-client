import uiScriptLocale

UI_WIDTH	= 377
UI_HEIGHT	= 189

window = {
	"name" : "MainWindow",
	"style" : ("movable", "float",),
	"x" : SCREEN_WIDTH / 2 - UI_WIDTH / 2,
	"y" : SCREEN_HEIGHT / 2 - UI_HEIGHT / 2,
	"width" : UI_WIDTH,
	"height" : UI_HEIGHT,
	"children" :
	(
		{
			"name" : "Board",
			"type" : "board",
			# "style" : ("attach",),
			"x" : 0,
			"y" : 0,
			"width" : UI_WIDTH,
			"height" : UI_HEIGHT,
			"children" :
			(
				## Title
				{
					"name" : "titlebar",
					"type" : "titlebar",
					"style" : ("attach",),

					"x" : 7,
					"y" : 7,

					"width" : 363,
					"color" : "gray",

					"children" :
					(
						{ "name":"titlename", "type":"text", "x":0, "y":3, 
						"text" : "Skillerini Belirle", 
						"horizontal_align":"center", "text_horizontal_align":"center" },
					),
				},
				{
					"name" : "header",
					"type" : "image",
					"image" : "d:/ymir work/ui/skill.png",
					"x" : 8,
					"y" : 29,
				},
				# {
					# "name" : "ChooseText",
					# "type" : "text",
					# "x" : 123,
					# "y" : 27,
					# "text" : uiScriptLocale.skillchoose_text,
				# },
				{
					"name" : "SelectButton1",
					"type" : "button",
					"x" : 8,
					"y" : 142,
					"text" : "",
					"default_image" : "d:/ymir work/ui/public/myshop_deco/newlarge2.png",
					"over_image" : "d:/ymir work/ui/public/myshop_deco/newlarge33.png",
					"down_image" : "d:/ymir work/ui/public/myshop_deco/newlarge2.png",
				},
				{
					"name" : "SelectButton2",
					"type" : "button",
					"x" : 187,
					"y" : 142,
					"text" : "",
					"default_image" : "d:/ymir work/ui/public/myshop_deco/newlarge2.png",
					"over_image" : "d:/ymir work/ui/public/myshop_deco/newlarge33.png",
					"down_image" : "d:/ymir work/ui/public/myshop_deco/newlarge2.png",
				},
				# {
					# "name" : "CloseButton",
					# "type" : "button",
					# "x" : 204,
					# "y" : 55,
					# "text" : uiScriptLocale.skillchoose_cancel,
					# "default_image" : "d:/ymir work/ui/public/large_button_01.sub",
					# "over_image" : "d:/ymir work/ui/public/large_button_02.sub",
					# "down_image" : "d:/ymir work/ui/public/large_button_03.sub",
				# },
			),
		},
	),
}