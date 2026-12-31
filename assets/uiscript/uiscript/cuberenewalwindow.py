import uiScriptLocale


def button(name, x, y, text, size="middle"):
	path = "d:/ymir work/ui/public/" + size + "_button_"
	return {
		"name": name, "type": "button", "x": x, "y": y, "text": text,
		"default_image": path + "01.sub",
		"over_image": path + "02.sub",
		"down_image": path + "03.sub",
	}


def icon(name, x):
	return {
		"name": name, "type": "grid_table", "x": x, "y": 368,
		"start_index": 0, "x_count": 1, "y_count": 3,
		"x_step": 32, "y_step": 32, "image": "d:/ymir work/ui/public/Slot_Base.sub",
	}


def label(name, x, y):
	return {"name": name, "type": "text", "x": x, "y": y, "text": "", "text_horizontal_align": "center"}


children = [
	{
		"name": "TitleBar", "type": "titlebar", "x": 7, "y": 7, "width": 392, "color": "red",
		"children": ({"name": "TitleName", "type": "text", "x": 196, "y": 3,
			"text": uiScriptLocale.CUBE_RENEWAL_TITLE, "text_horizontal_align": "center"},),
	},
	{"name": "contentScrollbar", "type": "thin_scrollbar", "x": 383, "y": 42, "size": 310},
	{"name": "Divider", "type": "line", "x": 12, "y": 357, "width": 381, "height": 1, "color": 0xff77563a},
	icon("result", 30),
	button("minus", 8, 471, "-", "small"),
	{"name": "amount", "type": "editline", "x": 52, "y": 473, "width": 25,
		"height": 17, "input_limit": 3, "text": "1", "only_number": 1},
	button("plus", 77, 471, "+", "small"),
	label("NeedMoney", 280, 501),
	button("AcceptButton", 213, 530, uiScriptLocale.OK),
	button("CancelButton", 304, 530, uiScriptLocale.CANCEL),
]
for i in range(5):
	x = 132 + 54 * i
	children.append(icon("material%d" % i, x))
	children.append(label("count%d" % i, x + 16, 474))

window = {
	"name": "CubeRenewalWindow", "x": 0, "y": 0, "style": ("movable", "float"),
	"width": 406, "height": 565,
	"children": ({"name": "board", "type": "board", "x": 0, "y": 0,
		"width": 406, "height": 565, "children": tuple(children)},),
}
