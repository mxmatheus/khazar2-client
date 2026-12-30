import uiScriptLocale
import item
import app

COSTUME_START_INDEX = item.COSTUME_SLOT_START

_costume_slots = [
	{"index":COSTUME_START_INDEX+0, "x":61, "y":45, "width":32, "height":64},
	{"index":COSTUME_START_INDEX+1, "x":61, "y": 8, "width":32, "height":32},
]
if getattr(app, "ENABLE_WEAPON_COSTUME_SYSTEM", 0) and hasattr(item, "COSTUME_SLOT_WEAPON"):
	_costume_slots.append({"index":item.COSTUME_SLOT_WEAPON, "x":13, "y":13, "width":32, "height":96})

_costume_base_children = [
	{
		"name" : "CostumeSlot",
		"type" : "slot",

		"x" : 3,
		"y" : 3,

		"width" : 127,
		"height" : 145,

		"slot" : tuple(_costume_slots),
	},
]

if getattr(app, "ENABLE_HIDE_COSTUME_SYSTEM", 0):
	_costume_base_children.extend([
		{
			"name" : "BodyToolTipButton",
			"type" : "toggle_button",
			"x" : 61 + 32,
			"y" : 45,
			"tooltip_text" : getattr(uiScriptLocale, "HIDE_COSTUME", "Gizle"),
			"default_image" : "d:/ymir work/ui/pattern/visible_mark_01.tga",
			"over_image" : "d:/ymir work/ui/pattern/visible_mark_02.tga",
			"down_image" : "d:/ymir work/ui/pattern/visible_mark_03.tga",
		},
		{
			"name" : "HairToolTipButton",
			"type" : "toggle_button",
			"x" : 61 + 32,
			"y" : 9,
			"tooltip_text" : getattr(uiScriptLocale, "HIDE_COSTUME", "Gizle"),
			"default_image" : "d:/ymir work/ui/pattern/visible_mark_01.tga",
			"over_image" : "d:/ymir work/ui/pattern/visible_mark_02.tga",
			"down_image" : "d:/ymir work/ui/pattern/visible_mark_03.tga",
		},
	])
	if getattr(app, "ENABLE_WEAPON_COSTUME_SYSTEM", 0):
		_costume_base_children.append({
			"name" : "WeaponToolTipButton",
			"type" : "toggle_button",
			"x" : 13 + 32,
			"y" : 13,
			"tooltip_text" : getattr(uiScriptLocale, "HIDE_COSTUME", "Gizle"),
			"default_image" : "d:/ymir work/ui/pattern/visible_mark_01.tga",
			"over_image" : "d:/ymir work/ui/pattern/visible_mark_02.tga",
			"down_image" : "d:/ymir work/ui/pattern/visible_mark_03.tga",
		})

_extra_unique_slots = []
if hasattr(item, "EQUIPMENT_UNIQUE3"):
	_extra_unique_slots.append({"index":item.EQUIPMENT_UNIQUE3, "x":0, "y":0, "width":32, "height":32})
if hasattr(item, "EQUIPMENT_UNIQUE4"):
	_extra_unique_slots.append({"index":item.EQUIPMENT_UNIQUE4, "x":35, "y":0, "width":32, "height":32})
if hasattr(item, "EQUIPMENT_UNIQUE5"):
	_extra_unique_slots.append({"index":item.EQUIPMENT_UNIQUE5, "x":70, "y":0, "width":32, "height":32})
if getattr(app, "ENABLE_MOUNT_COSTUME_SYSTEM", 0) and hasattr(item, "COSTUME_SLOT_MOUNT"):
	_extra_unique_slots.append({"index":item.COSTUME_SLOT_MOUNT, "x":35, "y":37, "width":32, "height":32})

window = {
	"name" : "CostumeWindow",

	"x" : SCREEN_WIDTH - 175 - 140,
	"y" : SCREEN_HEIGHT - 37 - 565,

	"style" : ("movable", "float",),

	"width" : 140,
	"height" : 266,

	"children" :
	(
		{
			"name" : "board",
			"type" : "board",
			"style" : ("attach",),

			"x" : 0,
			"y" : 0,

			"width" : 140,
			"height" : 266,
			
			"children" :
			(
				## Title
				{
					"name" : "TitleBar",
					"type" : "titlebar",
					"style" : ("attach",),

					"x" : 6,
					"y" : 6,

					"width" : 130,
					"color" : "yellow",

					"children" :
					(
						{ "name":"TitleName", "type":"text", "x":60, "y":3, "text":uiScriptLocale.COSTUME_WINDOW_TITLE, "text_horizontal_align":"center" },
					),
				},

				## Equipment Slot
				{
					"name" : "Costume_Base",
					"type" : "image",

					"x" : 13,
					"y" : 38,

					"image" : "d:/ymir work/ui/costume/costume_bg.jpg",

					"children" : tuple(_costume_base_children),
				},

				## Extra Unique / Ring / Glove / Mount Slots
				{
					"name" : "ExtraUniqueSlot",
					"type" : "slot",

					"x" : 19,
					"y" : 178,

					"width" : 102,
					"height" : 70,

					"image" : "d:/ymir work/ui/public/slot_base.sub",

					"slot" : tuple(_extra_unique_slots),
				},

			),
		},
	),
}
