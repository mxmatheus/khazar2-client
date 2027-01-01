import app
import localeInfo

ROOT = "d:/ymir work/ui/game/12zi/bead/"

window = {
	"name" : "BeadWindow",

	"x" : SCREEN_WIDTH - 138,
	"y" : 34,

	"width" : 30,
	"height" : 30,

	"children" :
	(
		{
		
			"name" : "Bead_image",
			"type" : "button",

			"x" : 0,
			"y" : 0,

			"default_image" : ROOT + "bead_default.sub",
			"over_image" : ROOT + "bead_over.sub",
			"down_image" : ROOT + "bead_down.sub",
		},
		{
			"name" : "Beadcount",
			"type" : "text",
			"horizontal_align" : "right",
			"text" : "0",
			"outline" : 1,
			"x" : 18,
			"y" : 18,
		},
	),
}

if getattr(localeInfo, "IsARABIC", lambda: False)():
	window["x"] = SCREEN_WIDTH - 43
