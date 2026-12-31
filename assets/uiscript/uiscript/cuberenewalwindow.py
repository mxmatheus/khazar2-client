import uiScriptLocale

ROOT_PATH = "d:/ymir work/ui/game/cube/"
PUBLIC_PATH = "d:/ymir work/ui/public/"
PATTERN_PATH = "d:/ymir work/ui/pattern/"

LIST_WINDOW_WIDTH = 316
LIST_WINDOW_HEIGHT = 252
LIST_WINDOW_PATTERN_X_COUNT = (LIST_WINDOW_WIDTH - 32) // 16
LIST_WINDOW_PATTERN_Y_COUNT = (LIST_WINDOW_HEIGHT - 32) // 16

window = {
	"name" : "CubeRenewalWindow",
	"style" : ("movable", "float", ),

	"x" : 0,
	"y" : 0,

	"width" : 336,
	"height" : 488,

	"children" :
	(
		{
			"name" : "board",
			"type" : "board_with_titlebar",
			"style" : ("ltr", "attach", ),

			"x" : 0,
			"y" : 0,

			"width" : 336,
			"height" : 488,
			"title" : uiScriptLocale.CUBE_RENEWAL_TITLE,

			"children" :
			(
				## ItemList
				{
					"name" : "item_list_board",
					"type" : "window",
					"style": ("ltr",),

					"x" : 10,
					"y" : 32,

					"width"	: LIST_WINDOW_WIDTH,
					"height" : LIST_WINDOW_HEIGHT,

					"children" :
					(
						## LeftTop 1
						{
							"name" : "ListWindowLeftTop",
							"type" : "image",
							"style" : ("ltr",),
							"x" : 0,
							"y" : 0,
							"image" : PATTERN_PATH + "border_A_left_top.tga",
						},
						## RightTop 2
						{
							"name" : "ListWindowRightTop",
							"type" : "image",
							"style" : ("ltr",),
							"x" : LIST_WINDOW_WIDTH - 16,
							"y" : 0,
							"image" : PATTERN_PATH + "border_A_right_top.tga",
						},
						## LeftBottom 3
						{
							"name" : "ListWindowLeftBottom",
							"type" : "image",
							"style" : ("ltr",),
							"x" : 0,
							"y" : LIST_WINDOW_HEIGHT - 16,
							"image" : PATTERN_PATH + "border_A_left_bottom.tga",
						},
						## RightBottom 4
						{
							"name" : "ListWindowRightBottom",
							"type" : "image",
							"style" : ("ltr",),
							"x" : LIST_WINDOW_WIDTH - 16,
							"y" : LIST_WINDOW_HEIGHT - 16,
							"image" : PATTERN_PATH + "border_A_right_bottom.tga",
						},
						## topcenterImg 5
						{
							"name" : "ListWindowTopCenterImg",
							"type" : "expanded_image",
							"style" : ("ltr",),
							"x" : 16,
							"y" : 0,
							"image" : PATTERN_PATH + "border_A_top.tga",
							"rect" : (0.0, 0.0, LIST_WINDOW_PATTERN_X_COUNT, 0),
						},
						## leftcenterImg 6
						{
							"name" : "ListWindowLeftCenterImg",
							"type" : "expanded_image",
							"style" : ("ltr",),
							"x" : 0,
							"y" : 16,
							"image" : PATTERN_PATH + "border_A_left.tga",
							"rect" : (0.0, 0.0, 0, LIST_WINDOW_PATTERN_Y_COUNT),
						},
						## rightcenterImg 7
						{
							"name" : "ListWindowRightCenterImg",
							"type" : "expanded_image",
							"style" : ("ltr",),
							"x" : LIST_WINDOW_WIDTH - 16,
							"y" : 16,
							"image" : PATTERN_PATH + "border_A_right.tga",
							"rect" : (0.0, 0.0, 0, LIST_WINDOW_PATTERN_Y_COUNT),
						},
						## bottomcenterImg 8
						{
							"name" : "ListWindowBottomCenterImg",
							"type" : "expanded_image",
							"style" : ("ltr",),
							"x" : 16,
							"y" : LIST_WINDOW_HEIGHT - 16,
							"image" : PATTERN_PATH + "border_A_bottom.tga",
							"rect" : (0.0, 0.0, LIST_WINDOW_PATTERN_X_COUNT, 0),
						},
						## centerImg
						{
							"name" : "ListWindowCenterImg",
							"type" : "expanded_image",
							"style" : ("ltr",),
							"x" : 16,
							"y" : 16,
							"image" : PATTERN_PATH + "border_A_center.tga",
							"rect" : (0.0, 0.0, LIST_WINDOW_PATTERN_X_COUNT, LIST_WINDOW_PATTERN_Y_COUNT),
						},
						## Inner recipe container
						{
							"name" : "item_list_window",
							"type" : "window",
							"style": ("ltr",),
							"x" : 4,
							"y" : 4,
							"width"	: LIST_WINDOW_WIDTH - 8,
							"height" : LIST_WINDOW_HEIGHT - 8,
						},
					),
				},

				{
					"name" : "cube_list_scroll_bar",
					"type" : "scrollbar",
					"x" : 25,
					"y" : 38,
					"size" : 240,
					"horizontal_align" : "right",
				},

				## Official ItemSlot panel
				{
					"name" : "item_slot",
					"type" : "image",
					"style" : ("ltr", "attach"),
					"x" : 10,
					"y" : 284,
					"image" : ROOT_PATH + "cube_slot_bg.sub",

					"children" :
					(
						## Result Item Slot (1x3)
						{
							"name" : "result",
							"type" : "grid_table",
							"x" : 22,
							"y" : 11,
							"start_index" : 0,
							"x_count" : 1,
							"y_count" : 3,
							"x_step" : 32,
							"y_step" : 32,
						},

						## Material Slots (5 x 1x3)
						{ "name" : "material0", "type" : "grid_table", "x" : 86,  "y" : 11, "start_index" : 0, "x_count" : 1, "y_count" : 3, "x_step" : 32, "y_step" : 32 },
						{ "name" : "material1", "type" : "grid_table", "x" : 132, "y" : 11, "start_index" : 0, "x_count" : 1, "y_count" : 3, "x_step" : 32, "y_step" : 32 },
						{ "name" : "material2", "type" : "grid_table", "x" : 178, "y" : 11, "start_index" : 0, "x_count" : 1, "y_count" : 3, "x_step" : 32, "y_step" : 32 },
						{ "name" : "material3", "type" : "grid_table", "x" : 224, "y" : 11, "start_index" : 0, "x_count" : 1, "y_count" : 3, "x_step" : 32, "y_step" : 32 },
						{ "name" : "material4", "type" : "grid_table", "x" : 270, "y" : 11, "start_index" : 0, "x_count" : 1, "y_count" : 3, "x_step" : 32, "y_step" : 32 },

						## Result Item Qty Text
						{
							"name" : "result_qty_window",
							"type" : "window",
							"x" : 23,
							"y" : 115,
							"width"	: 36,
							"height" : 16,
							"children" :
							(
								{
									"name" : "amount",
									"type" : "editline",
									"x" : 4,
									"y" : 2,
									"width"	: 32,
									"height" : 15,
									"input_limit" : 3,
									"only_number" : 1,
									"text" : "1",
								},
							),
						},

						{
							"name" : "qty_sub_button",
							"type" : "button",
							"x" : 7,
							"y" : 117,
							"default_image" : ROOT_PATH + "cube_qty_sub_default.sub",
							"over_image" : ROOT_PATH + "cube_qty_sub_over.sub",
							"down_image" : ROOT_PATH + "cube_qty_sub_down.sub",
						},

						{
							"name" : "qty_add_button",
							"type" : "button",
							"x" : 61,
							"y" : 117,
							"default_image" : ROOT_PATH + "cube_qty_add_default.sub",
							"over_image" : ROOT_PATH + "cube_qty_add_over.sub",
							"down_image" : ROOT_PATH + "cube_qty_add_down.sub",
						},

						## Material qty labels
						{ "name" : "material_qty_window_0", "type" : "window", "x" : 81,  "y" : 115, "width" : 42, "height" : 16, "children" : ( { "name" : "count0", "type" : "text", "x" : 0, "y" : 0, "horizontal_align" : "center", "text_horizontal_align" : "center", "vertical_align" : "center", "text_vertical_align" : "center", "text" : "", }, ) },
						{ "name" : "material_qty_window_1", "type" : "window", "x" : 127, "y" : 115, "width" : 42, "height" : 16, "children" : ( { "name" : "count1", "type" : "text", "x" : 0, "y" : 0, "horizontal_align" : "center", "text_horizontal_align" : "center", "vertical_align" : "center", "text_vertical_align" : "center", "text" : "", }, ) },
						{ "name" : "material_qty_window_2", "type" : "window", "x" : 173, "y" : 115, "width" : 42, "height" : 16, "children" : ( { "name" : "count2", "type" : "text", "x" : 0, "y" : 0, "horizontal_align" : "center", "text_horizontal_align" : "center", "vertical_align" : "center", "text_vertical_align" : "center", "text" : "", }, ) },
						{ "name" : "material_qty_window_3", "type" : "window", "x" : 219, "y" : 115, "width" : 42, "height" : 16, "children" : ( { "name" : "count3", "type" : "text", "x" : 0, "y" : 0, "horizontal_align" : "center", "text_horizontal_align" : "center", "vertical_align" : "center", "text_vertical_align" : "center", "text" : "", }, ) },
						{ "name" : "material_qty_window_4", "type" : "window", "x" : 265, "y" : 115, "width" : 42, "height" : 16, "children" : ( { "name" : "count4", "type" : "text", "x" : 0, "y" : 0, "horizontal_align" : "center", "text_horizontal_align" : "center", "vertical_align" : "center", "text_vertical_align" : "center", "text" : "", }, ) },
					),
				},

				## Yang
				{
					"name" : "yang_icon",
					"type" : "image",
					"style" : ("ltr", ),
					"x" : 166,
					"y" : 430,
					"image" : ROOT_PATH + "cube_yang_icon.sub",
				},

				{
					"name" : "yang_textbg",
					"type" : "slotbar",
					"x" : 183,
					"y" : 427,
					"width" : 140,
					"height" : 18,
					"children" :
					(
						{
							"name" : "NeedMoney",
							"type" : "text",
							"x" : 7,
							"y" : 2,
							"horizontal_align" : "right",
							"text_horizontal_align" : "right",
							"text" : "",
						},
					),
				},

				{
					"name" : "AcceptButton",
					"type" : "button",
					"x" : 141,
					"y" : 453,
					"text" : uiScriptLocale.OK,
					"default_image" : PUBLIC_PATH + "large_button_01.sub",
					"over_image" : PUBLIC_PATH + "large_button_02.sub",
					"down_image" : PUBLIC_PATH + "large_button_03.sub",
				},

				{
					"name" : "CancelButton",
					"type" : "button",
					"x" : 229,
					"y" : 453,
					"text" : uiScriptLocale.CANCEL,
					"default_image" : PUBLIC_PATH + "large_button_01.sub",
					"over_image" : PUBLIC_PATH + "large_button_02.sub",
					"down_image" : PUBLIC_PATH + "large_button_03.sub",
				},
			),
		},
	),
}
