BOARD_WIDTH = 500
BOARD_HEIGHT = 185

window = {
	"name" : "shout",

	"x" : 0,
	"y" : 0,

	"style" : ("movable", "float",),

	"width" : BOARD_WIDTH,
	"height" : BOARD_HEIGHT,

	"children" :
	(
		{
			"name" : "board",
			"type" : "board_with_titlebar",

			"x" : 0,
			"y" : 0,
			"width" : BOARD_WIDTH,
			"height" : BOARD_HEIGHT,

			"title" : "Otomatik Bağırma (F10)",

			"children" :
			(
				{
					"name" : "oyuncu",
					"type" : "thinboard_circle",

					"x" : 15,
					"y" : 35,
					"width" : 470,
					"height" : 95,

					"children" :
					(
						{
							"name" : "bilgi",
							"type" : "text",
							"x" : 0,
							"y" : 8,
							"text" : "Gönderilecek mesajı yazın",
							"horizontal_align" : "center",
							"text_horizontal_align" : "center",
						},
						{
							"name" : "yazibar",
							"type" : "slotbar",
							"x" : 10,
							"y" : 28,
							"width" : 450,
							"height" : 56,

							"children" :
							(
								{
									"name" : "CommentValue",
									"type" : "editline",
									"x" : 6,
									"y" : 6,
									"width" : 438,
									"height" : 44,
									"input_limit" : 200,
									"text" : "",
								},
							),
						},
					),
				},
				{
					"name" : "alttextbutton",
					"type" : "thinboard_circle",

					"x" : 15,
					"y" : 136,
					"width" : 470,
					"height" : 38,

					"children" :
					(
						{
							"name" : "baslat",
							"type" : "button",
							"x" : 10,
							"y" : 8,
							"default_image" : "d:/ymir work/ui/buton/1.tga",
							"over_image" : "d:/ymir work/ui/buton/2.tga",
							"down_image" : "d:/ymir work/ui/buton/3.tga",
							"text" : "Başlat",
						},
						{
							"name" : "durdur",
							"type" : "button",
							"x" : 165,
							"y" : 8,
							"default_image" : "d:/ymir work/ui/buton/1.tga",
							"over_image" : "d:/ymir work/ui/buton/2.tga",
							"down_image" : "d:/ymir work/ui/buton/3.tga",
							"text" : "Durdur",
						},
						{
							"name" : "temizle",
							"type" : "button",
							"x" : 320,
							"y" : 8,
							"default_image" : "d:/ymir work/ui/buton/1.tga",
							"over_image" : "d:/ymir work/ui/buton/2.tga",
							"down_image" : "d:/ymir work/ui/buton/3.tga",
							"text" : "Temizle",
						},
					),
				},
			),
		},
	),
}
