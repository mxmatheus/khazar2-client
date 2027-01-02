# -*- coding: utf-8 -*-
IMG_DIR = "d:/ymir work/ui/game/advanced_game_options/"

TITLE_IMAGE_TEXT_X = 5
TITLE_IMAGE_TEXT_Y = 4
OPTION_START_X = 17
RADIO_BUTTON_TEXT_X = 24
PRIMARY_COLOR = 0xffd0c2b7
SECONDARY_COLOR = 0xff9f9892


def _radio(name, x, y, text):
	return {
		"name" : name,
		"type" : "radio_button",
		"x" : x,
		"y" : y,
		"text" : text,
		"text_x" : RADIO_BUTTON_TEXT_X,
		"default_image" : IMG_DIR + "radio_unselected.png",
		"over_image" : IMG_DIR + "radio_unselected.png",
		"down_image" : IMG_DIR + "radio_selected.png",
	}


def _title(name, title_name, text):
	return {
		"name" : name,
		"type" : "expanded_image",
		"x" : 5,
		"y" : 0,
		"image" : IMG_DIR + "option_title.png",
		"children" : (
			{
				"name" : title_name,
				"type" : "text",
				"x" : TITLE_IMAGE_TEXT_X,
				"y" : TITLE_IMAGE_TEXT_Y,
				"text_horizontal_align" : "left",
				"text" : text,
			},
		),
	}


def _label(name, x, y, text):
	return {
		"name" : name,
		"type" : "text",
		"x" : x,
		"y" : y,
		"text_horizontal_align" : "left",
		"text" : text,
		"color" : SECONDARY_COLOR,
	}


window = {
	"name" : "GameOptionDialog",
	"style" : (),
	"x" : 222,
	"y" : 1,
	"width" : 371,
	"height" : 404,
	"children" : (
		# 1. Genel Profil & FPS Limiti
		{
			"name" : "gfx_profile_window",
			"type" : "window",
			"x" : 0,
			"y" : 4,
			"width" : 365,
			"height" : 82,
			"children" : (
				_title("gfx_profile_title_img", "title_gfx_profile", "Genel Grafik Profili"),
				_radio("gfx_profile_0", OPTION_START_X, 32, "Klasik"),
				_radio("gfx_profile_1", OPTION_START_X + 100, 32, "Yeni Nesil"),
				_radio("gfx_profile_2", OPTION_START_X + 215, 32, "Ozel"),
				_label("gfx_fps_lbl", 12, 57, "FPS Limiti:"),
				_radio("gfx_fps_0", 78, 56, "60"),
				_radio("gfx_fps_1", 136, 56, "144"),
				_radio("gfx_fps_2", 198, 56, "240"),
				_radio("gfx_fps_3", 262, 56, "Sinirsiz"),
			),
		},
		# 2. Atmosfer & Gokyuzu
		{
			"name" : "gfx_atmosphere_window",
			"type" : "window",
			"x" : 0,
			"y" : 88,
			"width" : 365,
			"height" : 158,
			"children" : (
				_title("gfx_atmo_title_img", "title_gfx_atmo", "Atmosfer & Gokyuzu"),
				_label("gfx_sky_lbl", 12, 30, "Gokyuzu:"),
				_radio("gfx_sky_0", 72, 29, "Klasik"),
				_radio("gfx_sky_1", 142, 29, "Gunduz"),
				_radio("gfx_sky_2", 218, 29, "Gun B."),
				_radio("gfx_sky_3", 292, 29, "Gece"),
				_label("gfx_skyfog_lbl", 12, 55, "Sis Uyumu:"),
				_radio("gfx_skyfog_0", 90, 54, "Kapali"),
				_radio("gfx_skyfog_1", 175, 54, "Acik"),
				_label("gfx_view_lbl", 12, 80, "Gorus:"),
				_radio("gfx_view_0", 90, 79, "Yakin"),
				_radio("gfx_view_1", 175, 79, "Orta"),
				_radio("gfx_view_2", 260, 79, "Uzak"),
				_label("gfx_weather_lbl", 12, 105, "Hava:"),
				_radio("gfx_weather_0", 90, 104, "Acik"),
				_radio("gfx_weather_1", 175, 104, "Yagmur"),
				_label("gfx_heightfog_lbl", 12, 130, "Vadi Sisi:"),
				_radio("gfx_heightfog_0", 90, 129, "Kapali"),
				_radio("gfx_heightfog_1", 175, 129, "Acik"),
			),
		},
		# 3. Isik & Post-Process
		{
			"name" : "gfx_post_window",
			"type" : "window",
			"x" : 0,
			"y" : 248,
			"width" : 365,
			"height" : 182,
			"children" : (
				_title("gfx_post_title_img", "title_gfx_post", "Isik & Post-Process"),
				_label("gfx_godrays_lbl", 12, 30, "Godrays:"),
				_radio("gfx_godrays_0", 90, 29, "Kapali"),
				_radio("gfx_godrays_1", 175, 29, "Dusuk"),
				_radio("gfx_godrays_2", 260, 29, "Yuksek"),
				_label("gfx_bloom_lbl", 12, 55, "Bloom:"),
				_radio("gfx_bloom_0", 90, 54, "Kapali"),
				_radio("gfx_bloom_1", 175, 54, "Yumusak"),
				_radio("gfx_bloom_2", 260, 54, "Guclu"),
				_label("gfx_aces_lbl", 12, 80, "ACES:"),
				_radio("gfx_aces_0", 90, 79, "Kapali"),
				_radio("gfx_aces_1", 175, 79, "Canli"),
				_radio("gfx_aces_2", 260, 79, "Sinematik"),
				_label("gfx_shadow_lbl", 12, 105, "Golge:"),
				_radio("gfx_shadow_0", 72, 104, "Kapali"),
				_radio("gfx_shadow_1", 142, 104, "Dusuk"),
				_radio("gfx_shadow_2", 218, 104, "Orta"),
				_radio("gfx_shadow_3", 292, 104, "Yuksek"),
				_label("gfx_rim_lbl", 12, 130, "Kenar Isigi:"),
				_radio("gfx_rim_0", 90, 129, "Kapali"),
				_radio("gfx_rim_1", 175, 129, "Acik"),
				_label("gfx_dof_lbl", 12, 155, "DoF:"),
				_radio("gfx_dof_0", 90, 154, "Kapali"),
				_radio("gfx_dof_1", 175, 154, "Hafif"),
			),
		},
		# 4. Doku & Dunya
		{
			"name" : "gfx_world_window",
			"type" : "window",
			"x" : 0,
			"y" : 432,
			"width" : 365,
			"height" : 234,
			"children" : (
				_title("gfx_world_title_img", "title_gfx_world", "Doku & Dunya"),
				_label("gfx_aniso_lbl", 12, 30, "Aniso:"),
				_radio("gfx_aniso_0", 72, 29, "Kapali"),
				_radio("gfx_aniso_1", 142, 29, "4x"),
				_radio("gfx_aniso_2", 218, 29, "8x"),
				_radio("gfx_aniso_3", 292, 29, "16x"),
				_label("gfx_sharpen_lbl", 12, 55, "Keskinlik:"),
				_radio("gfx_sharpen_0", 90, 54, "Kapali"),
				_radio("gfx_sharpen_1", 175, 54, "Dusuk"),
				_radio("gfx_sharpen_2", 260, 54, "Orta"),
				_label("gfx_water_lbl", 12, 80, "Su:"),
				_radio("gfx_water_0", 90, 79, "Klasik"),
				_radio("gfx_water_1", 175, 79, "Yeni Nesil"),
				_label("gfx_wind_lbl", 12, 105, "Ruzgar:"),
				_radio("gfx_wind_0", 90, 104, "Kapali"),
				_radio("gfx_wind_1", 175, 104, "Acik"),
				_label("gfx_fxaa_lbl", 12, 130, "FXAA (Anlik):"),
				_radio("gfx_fxaa_0", 110, 129, "Kapali"),
				_radio("gfx_fxaa_1", 195, 129, "Acik"),
				_label("gfx_ssao_lbl", 12, 155, "SSAO:"),
				_radio("gfx_ssao_0", 90, 154, "Kapali"),
				_radio("gfx_ssao_1", 175, 154, "Acik"),
				_label("gfx_pointlights_lbl", 12, 180, "Nokta Isik:"),
				_radio("gfx_pointlights_0", 90, 179, "Kapali"),
				_radio("gfx_pointlights_1", 175, 179, "Acik"),
				_label("gfx_msaa_lbl", 12, 205, "MSAA (*):"),
				_radio("gfx_msaa_0", 90, 204, "Kapali"),
				_radio("gfx_msaa_1", 175, 204, "2x"),
				_radio("gfx_msaa_2", 260, 204, "4x"),
			),
		},
	),
}
