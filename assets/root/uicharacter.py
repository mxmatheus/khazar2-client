import ui
import uiScriptLocale
import app
import net
import dbg
import snd
import player
import mouseModule
import wndMgr
import skill
import playerSettingModule
import quest
import localeInfo
import uiToolTip
import constInfo
import emotion
import chr

SHOW_ONLY_ACTIVE_SKILL = False
SHOW_LIMIT_SUPPORT_SKILL_LIST = []
HIDE_SUPPORT_SKILL_POINT = True

FACE_IMAGE_DICT = {
	playerSettingModule.RACE_WARRIOR_M	: "icon/face/warrior_m.tga",
	playerSettingModule.RACE_WARRIOR_W	: "icon/face/warrior_w.tga",
	playerSettingModule.RACE_ASSASSIN_M	: "icon/face/assassin_m.tga",
	playerSettingModule.RACE_ASSASSIN_W	: "icon/face/assassin_w.tga",
	playerSettingModule.RACE_SURA_M		: "icon/face/sura_m.tga",
	playerSettingModule.RACE_SURA_W		: "icon/face/sura_w.tga",
	playerSettingModule.RACE_SHAMAN_M	: "icon/face/shaman_m.tga",
	playerSettingModule.RACE_SHAMAN_W	: "icon/face/shaman_w.tga",
}
def unsigned32(n):
	return n & 0xFFFFFFFF
	
from _weakref import proxy as _qr_proxy

QUEST_TYPE_MAIN = getattr(quest, "QUEST_TYPE_MAIN", 0)
QUEST_TYPE_SUB = getattr(quest, "QUEST_TYPE_SUB", 1)
QUEST_TYPE_LEVELUP = getattr(quest, "QUEST_TYPE_LEVELUP", 2)
QUEST_TYPE_EVENT = getattr(quest, "QUEST_TYPE_EVENT", 3)
QUEST_TYPE_COLLECTION = getattr(quest, "QUEST_TYPE_COLLECTION", 4)
QUEST_TYPE_SYSTEM = getattr(quest, "QUEST_TYPE_SYSTEM", 5)
QUEST_TYPE_SCROLL = getattr(quest, "QUEST_TYPE_SCROLL", 6)
QUEST_TYPE_DAILY = getattr(quest, "QUEST_TYPE_DAILY", 7)

QUEST_STRING_TYPE_NORMAL = getattr(quest, "QUEST_STRING_TYPE_NORMAL", 0)
QUEST_STRING_TYPE_CLOCK = getattr(quest, "QUEST_STRING_TYPE_CLOCK", 1)
QUEST_STRING_TYPE_COUNT = getattr(quest, "QUEST_STRING_TYPE_COUNT", 2)

QUEST_LABEL_TAB_COLOR_IMG_DICT = {
	QUEST_TYPE_MAIN : "d:/ymir work/ui/quest_re/tabcolor_1_main.tga",
	QUEST_TYPE_SUB : "d:/ymir work/ui/quest_re/tabcolor_2_sub.tga",
	QUEST_TYPE_LEVELUP : "d:/ymir work/ui/quest_re/tabcolor_3_levelup.tga",
	QUEST_TYPE_EVENT : "d:/ymir work/ui/quest_re/tabcolor_4_event.tga",
	QUEST_TYPE_COLLECTION : "d:/ymir work/ui/quest_re/tabcolor_5_collection.tga",
	QUEST_TYPE_SYSTEM : "d:/ymir work/ui/quest_re/tabcolor_6_system.tga",
	QUEST_TYPE_SCROLL : "d:/ymir work/ui/quest_re/tabcolor_7_scroll.tga",
	QUEST_TYPE_DAILY : "d:/ymir work/ui/quest_re/tabcolor_8_daily.tga",
}

def _GetQuestLabelNames():
	return {
		QUEST_TYPE_MAIN : getattr(uiScriptLocale, "QUEST_UI_TEXT_MAIN", "Ana Görevler"),
		QUEST_TYPE_SUB : getattr(uiScriptLocale, "QUEST_UI_TEXT_SUB", "Yan Görevler"),
		QUEST_TYPE_LEVELUP : getattr(uiScriptLocale, "QUEST_UI_TEXT_LEVELUP", "Av Görevleri"),
		QUEST_TYPE_EVENT : getattr(uiScriptLocale, "QUEST_UI_TEXT_EVENT", "Etkinlik Görevleri"),
		QUEST_TYPE_COLLECTION : getattr(uiScriptLocale, "QUEST_UI_TEXT_COLLECTION", "Biyolog Görevleri"),
		QUEST_TYPE_SYSTEM : getattr(uiScriptLocale, "QUEST_UI_TEXT_SYSTEM", "Oyun Görevleri"),
		QUEST_TYPE_SCROLL : getattr(uiScriptLocale, "QUEST_UI_TEXT_SCROLL", "Görev Kitapları"),
		QUEST_TYPE_DAILY : getattr(uiScriptLocale, "QUEST_UI_TEXT_DAILY", "Günlük Görevler"),
	}

def _MeasureTextWidth(text):
	try:
		if hasattr(app, "GetTextWidth"):
			return app.GetTextWidth(text)
		tl = ui.TextLine()
		tl.SetText(text)
		return tl.GetTextSize()[0]
	except Exception:
		return len(text) * 6

def _ClassifyQuestType(title):
	t = (title or "").lower()
	if any(k in t for k in ("biyolog", "biolog", "araştırmacı", "arastirmaci", "dişi", "disi", "lanet", "şeytan hatırası", "buz topu", "zelkova", "tugyi", "kırmızı hayalet", "lider notu", "bilgelik")):
		return QUEST_TYPE_COLLECTION
	if any(k in t for k in ("günlük", "gunluk", "daily")):
		return QUEST_TYPE_DAILY
	if any(k in t for k in ("etkinlik", "event", "ox", "ayışığı", "ayisigi", "turnuva", "yılbaşı", "ramazan")):
		return QUEST_TYPE_EVENT
	if any(k in t for k in ("av ", "avı", "avi", "avlama", "hunt", "seviye", "level", "öldür", "oldur")):
		return QUEST_TYPE_LEVELUP
	if any(k in t for k in ("görev kitab", "gorev kitab", "mission book", "kolay", "orta", "zor", "uzman", "prens")):
		return QUEST_TYPE_SCROLL
	if any(k in t for k in ("sistem", "system", "bilgi", "duyuru", "pazar", "depo", "yüzük", "yuzuk", "at ", "lonca")):
		return QUEST_TYPE_SYSTEM
	if any(k in t for k in ("yan ", "side", "rica", "teslim", "yardım", "yardim")):
		return QUEST_TYPE_SUB
	return QUEST_TYPE_MAIN

def _FindQuestArrayIndex(quest_index):
	try:
		cnt = quest.GetQuestCount()
		for i in range(cnt):
			if quest.GetQuestIndex(i) == quest_index:
				return i
	except Exception:
		pass
	return -1

class QuestDescObject(ui.Window):
	WIDTH = 222
	HEIGHT = 15
	DESC_TEXT_MAX_WIDTH = 188

	def __init__(self, parent, quest_index, desc_data = ""):
		ui.Window.__init__(self)
		self.parent = parent
		self.quest_index = quest_index
		self.desc_data = desc_data
		self.quest_text = None
		self.quest_string_type = QUEST_STRING_TYPE_NORMAL
		self.SetParent(parent)

		contents_window = ui.Window()
		contents_window.SetParent(self)
		contents_window.SetSize(self.WIDTH, self.HEIGHT)
		contents_window.SetPosition(15, 0)
		contents_window.Show()
		self.contents_window = contents_window

		contents_textline = ui.TextLine()
		contents_textline.SetParent(self.contents_window)
		contents_textline.SetText(desc_data)
		contents_textline.SetPosition(0, 0)
		contents_textline.Show()
		self.contents_textline = contents_textline

		ui.Window.Show(self)

	def SetQuestText(self, text):
		text = text or ""
		if _MeasureTextWidth(text) > self.DESC_TEXT_MAX_WIDTH:
			short = text
			while len(short) > 3 and _MeasureTextWidth(short + "...") > self.DESC_TEXT_MAX_WIDTH:
				short = short[:-1]
			string = short + "..."
		else:
			string = text
		self.quest_text = text
		self.contents_textline.SetText(string)

	def SetQuestStringType(self, qtype):
		self.quest_string_type = qtype

	def __UpdateQuestClock(self):
		arrIdx = _FindQuestArrayIndex(self.quest_index)
		if arrIdx < 0:
			return
		try:
			(last_name, last_time) = quest.GetQuestLastTime(arrIdx)
		except Exception:
			return
		clock_text = localeInfo.QUEST_UNLIMITED_TIME
		if len(last_name) > 0:
			if last_time <= 0:
				clock_text = localeInfo.QUEST_TIMEOVER
			else:
				second = int(last_time % 60)
				minute = int((last_time // 60) % 60)
				hour = int((last_time // 60) // 60) % 24
				clock_text = last_name + " : "
				if hour > 0:
					clock_text += str(hour) + localeInfo.QUEST_HOUR + " "
				if minute > 0:
					clock_text += str(minute) + localeInfo.QUEST_MIN
				if second > 0 and minute < 1:
					clock_text += str(second) + localeInfo.QUEST_SEC
		self.contents_textline.SetText(clock_text)

	def OnUpdate(self):
		if self.quest_string_type == QUEST_STRING_TYPE_CLOCK:
			self.__UpdateQuestClock()

class QuestObject(ui.Window):
	def __init__(self, parent, quest_index, is_confirmed, is_letter = False):
		ui.Window.__init__(self)
		self.parent = parent
		self.quest_index = quest_index
		self.is_confirmed = is_confirmed
		self.is_letter = is_letter
		self.desc_list = []

		self.SetParent(self.parent)
		self.SetOnMouseLeftButtonUpEvent(ui.__mem_func__(self.__ClickQuest))

		line = ui.ImageBox()
		line.LoadImage("d:/ymir work/ui/quest_re/quest_list_line_01.tga")
		line.SetParent(self)
		line.Hide()
		self.line = line

		new_image = ui.ImageBox()
		new_image.SetParent(self)
		new_image.AddFlag("not_pick")
		new_image.SetPosition(3, 4)
		new_image.LoadImage("d:/ymir work/ui/quest_re/quest_new.tga")
		if not self.is_confirmed:
			new_image.Show()
		else:
			new_image.Hide()
		self.new_image = new_image

		ui.Window.Hide(self)

	def AddLine(self):
		if not self.desc_list:
			return
		_, y = self.desc_list[-1].GetLocalPosition()
		if self.line:
			self.line.SetPosition(4, y + 15)
			self.line.Show()

	def RemoveLine(self):
		if self.line:
			self.line.Hide()

	def ReplaceDesc(self, desc_list):
		for d in self.desc_list:
			d.Hide()
		self.desc_list = []

		for i, desc_data in enumerate(desc_list):
			if i == QUEST_STRING_TYPE_CLOCK:
				(clock_last_name, clock_last_time) = desc_data
				desc_object = QuestDescObject(self, self.quest_index)
				desc_object.SetQuestStringType(i)
				if len(clock_last_name) <= 0:
					clock_text = getattr(localeInfo, "QUEST_UNLIMITED_TIME", "Süre sınırı yok")
					desc_object.contents_textline.SetPackedFontColor(0xff9f9892)
				elif clock_last_time <= 0:
					clock_text = localeInfo.QUEST_TIMEOVER
					desc_object.contents_textline.SetPackedFontColor(0xffd06060)
				else:
					quest_last_minute = int(clock_last_time // 60)
					quest_last_sec = int(clock_last_time % 60)
					clock_text = clock_last_name + " : "
					if quest_last_minute > 0:
						clock_text += str(quest_last_minute) + localeInfo.QUEST_MIN
						if quest_last_sec > 0:
							clock_text += " "
					if quest_last_sec > 0:
						clock_text += str(quest_last_sec) + localeInfo.QUEST_SEC
					desc_object.contents_textline.SetPackedFontColor(0xffcab5a4)
				desc_object.SetQuestText(clock_text)
				self.desc_list.append(desc_object)
			elif i == QUEST_STRING_TYPE_COUNT:
				(quest_counter_name, quest_counter_value) = desc_data
				if len(quest_counter_name) <= 0:
					continue
				desc_object = QuestDescObject(self, self.quest_index)
				desc_object.SetQuestStringType(i)
				desc_object.SetQuestText("%s : %d" % (quest_counter_name, quest_counter_value))
				self.desc_list.append(desc_object)
			else:
				desc_object = QuestDescObject(self, self.quest_index)
				desc_object.SetQuestStringType(i)
				desc_object.SetQuestText(desc_data)
				self.desc_list.append(desc_object)

	def SetConfirmed(self, is_confirmed):
		self.is_confirmed = is_confirmed
		if not self.is_confirmed:
			self.new_image.Show()
		else:
			self.new_image.Hide()

	def IsConfirmed(self):
		return self.is_confirmed

	def Arrange(self):
		y = 0
		for desc_obj in self.desc_list:
			desc_obj.SetPosition(0, y)
			y += 15

	def __ClickQuest(self):
		import event
		if self.is_letter:
			event.QuestButtonClick(self.quest_index)
		else:
			event.QuestButtonClick(-2147483648 + self.quest_index)
		self.is_confirmed = True
		self.new_image.Hide()
		if self.parent:
			self.parent.CheckNewImage()

	def GetDescCount(self):
		return len(self.desc_list)

class QuestCategory(ui.Window):
	BOARD_WIDTH = 222
	BOARD_HEIGHT = 334
	TAB_WIDTH = 222
	TAB_HEIGHT = 22

	def __init__(self, clipping_mask_window, parent, quest_type):
		self.clipping_mask_window = clipping_mask_window
		self.parent = parent
		self.quest_type = quest_type
		self.x = 0
		self.y = 0
		self.height = 0
		self.quest_dict = {}
		self.is_on = False

		ui.Window.__init__(self)
		self.SetParent(self.clipping_mask_window)
		self.SetSize(self.BOARD_WIDTH, self.TAB_HEIGHT)

		name_window = ui.Window()
		name_window.SetParent(self)
		name_window.SetPosition(0, 0)
		name_window.SetSize(self.TAB_WIDTH, self.TAB_HEIGHT)
		name_window.SetOnMouseLeftButtonUpEvent(ui.__mem_func__(self.__ClickLabel))
		name_window.Show()
		self.name_window = name_window

		label_image = ui.ImageBox()
		label_image.SetParent(self.name_window)
		label_image.AddFlag("not_pick")
		label_image.SetPosition(0, 0)
		label_image.LoadImage("d:/ymir work/ui/quest_re/quest_tab_01.tga")
		label_image.Show()
		self.label_image = label_image

		opened_image = ui.ImageBox()
		opened_image.SetParent(self.name_window)
		opened_image.AddFlag("not_pick")
		opened_image.SetPosition(4, 2)
		opened_image.LoadImage("d:/ymir work/ui/quest_re/quest_up.tga")
		opened_image.Hide()
		self.opened_image = opened_image

		closed_image = ui.ImageBox()
		closed_image.SetParent(self.name_window)
		closed_image.AddFlag("not_pick")
		closed_image.SetPosition(4, 2)
		closed_image.LoadImage("d:/ymir work/ui/quest_re/quest_down.tga")
		closed_image.Show()
		self.closed_image = closed_image

		quest_exist_image = ui.ImageBox()
		quest_exist_image.SetParent(self.name_window)
		quest_exist_image.AddFlag("not_pick")
		quest_exist_image.SetPosition(188, 12)
		if quest_type in QUEST_LABEL_TAB_COLOR_IMG_DICT:
			quest_exist_image.LoadImage(QUEST_LABEL_TAB_COLOR_IMG_DICT[quest_type])
		quest_exist_image.Hide()
		self.quest_exist_image = quest_exist_image

		labelNames = _GetQuestLabelNames()
		labelText = labelNames.get(quest_type, "")
		name_textline = ui.TextLine()
		name_textline.SetParent(self.name_window)
		name_textline.SetPosition(24, 2)
		name_textline.SetText(labelText)
		name_textline.SetPackedFontColor(0xffCEC6B5)
		name_textline.Show()
		self.name_textline = name_textline

		new_image = ui.ImageBox()
		new_image.SetParent(self.name_window)
		new_image.AddFlag("not_pick")
		new_image.LoadImage("d:/ymir work/ui/quest_re/quest_new.tga")
		new_image.SetPosition(_MeasureTextWidth(labelText) + 30, 5)
		new_image.Hide()
		self.new_image = new_image

		ui.Window.Show(self)

	def __ShowClosedImg(self):
		self.opened_image.Hide()
		self.closed_image.Show()

	def __ShowOpenedImg(self):
		self.closed_image.Hide()
		self.opened_image.Show()

	def OpenCategory(self):
		if self.quest_dict and not self.is_on:
			self.__ClickLabel()

	def CloseCategory(self):
		self.is_on = False
		for item in self.quest_dict.values():
			item.Hide()
		self.__ShowClosedImg()
		self.__Arrange()

	def __ClickLabel(self):
		if not self.quest_dict:
			self.is_on = False
			self.__ShowClosedImg()
			return
		self.is_on = not self.is_on
		if self.is_on:
			self.__ShowOpenedImg()
		else:
			self.__ShowClosedImg()
		for item in self.quest_dict.values():
			if self.is_on:
				item.Show()
			else:
				item.Hide()
		self.__Arrange()

	def CheckNewImage(self):
		for item in self.quest_dict.values():
			if not item.IsConfirmed():
				self.new_image.Show()
				return
		self.new_image.Hide()

	def ReplaceQuest(self, quest_index, is_confirmed, desc_data_list, is_letter = False):
		if quest_index not in self.quest_dict:
			quest_obj = QuestObject(self, quest_index, is_confirmed, is_letter)
		else:
			quest_obj = self.quest_dict[quest_index]
			quest_obj.is_letter = is_letter
		quest_obj.ReplaceDesc(desc_data_list)
		if getattr(app, "__BL_CLIP_MASK__", 0):
			quest_obj.SetClippingMaskWindow(self.clipping_mask_window)
		if self.is_on:
			quest_obj.Show()
		self.quest_dict[quest_index] = quest_obj
		self.quest_exist_image.Show()
		if not is_confirmed:
			self.new_image.Show()
		self.__Arrange()

	def ClearQuests(self):
		for item in self.quest_dict.values():
			item.Hide()
		self.quest_dict = {}
		self.is_on = False
		self.__ShowClosedImg()
		self.new_image.Hide()
		self.quest_exist_image.Hide()

	def DeleteQuest(self, quest_index):
		if quest_index in self.quest_dict:
			self.quest_dict[quest_index].Hide()
			del self.quest_dict[quest_index]
		if not self.quest_dict:
			self.is_on = False
			self.__ShowClosedImg()
			self.new_image.Hide()
			self.quest_exist_image.Hide()
		self.__Arrange()

	def __Arrange(self):
		y = self.TAB_HEIGHT
		items = list(self.quest_dict.items())
		for index, (key, item) in enumerate(items):
			desc_h = max(1, item.GetDescCount()) * 15 + 5
			item.SetSize(self.TAB_WIDTH, desc_h)
			item.SetPosition(0, y)
			item.Arrange()
			if index < len(items) - 1:
				item.AddLine()
			else:
				item.RemoveLine()
			y += desc_h
		self.SetSize(self.BOARD_WIDTH, y if self.is_on else self.TAB_HEIGHT)
		if self.parent:
			self.parent.ChildHeightChanged(self.quest_type)

	def IsOn(self):
		return self.is_on

	def GetQuestObjectHeight(self):
		h = 0
		for item in self.quest_dict.values():
			h += max(1, item.GetDescCount()) * 15 + 5
		return h

	def UpdateYPosition(self, pos):
		self.SetPosition(self.x, int(self.y - pos))

	def UpdatePosition(self, x, y):
		self.x = x
		self.y = y
		self.SetPosition(self.x, self.y)

class QuestCategoryGroup(ui.Window):
	LABEL_HEIGHT = 22
	SCROLL_STEP = 18
	BOARD_HEIGHT = 328

	def __init__(self, clipping_mask_window, scroll_object):
		ui.Window.__init__(self)
		self.clipping_mask_window = _qr_proxy(clipping_mask_window)
		self.scroll = scroll_object
		self.scroll.SetScrollEvent(ui.__mem_func__(self.__ScrollEvent))
		self.diff_height = 0
		self.quest_category_dict = {}
		for quest_type in sorted(QUEST_LABEL_TAB_COLOR_IMG_DICT.keys()):
			cat = QuestCategory(self.clipping_mask_window, self, quest_type)
			if getattr(app, "__BL_CLIP_MASK__", 0):
				cat.SetClippingMaskWindow(self.clipping_mask_window)
			self.quest_category_dict[quest_type] = cat
		self.__Arrange()
		self.__RefreshScroll()

	def ClearAll(self):
		for cat in self.quest_category_dict.values():
			cat.ClearQuests()
		self.__Arrange()
		self.__RefreshScroll()

	def ReplaceQuest(self, quest_type, quest_index, is_confirmed, desc_data_list, is_letter = False):
		if quest_type in self.quest_category_dict:
			self.quest_category_dict[quest_type].ReplaceQuest(quest_index, is_confirmed, desc_data_list, is_letter)

	def DeleteQuest(self, quest_type, quest_index):
		if quest_type in self.quest_category_dict:
			self.quest_category_dict[quest_type].DeleteQuest(quest_index)

	def ChildHeightChanged(self, quest_type):
		self.__Arrange()
		self.__RefreshScroll()

	def __ScrollEvent(self):
		pos = self.scroll.GetPos() * self.diff_height
		for item in self.quest_category_dict.values():
			item.UpdateYPosition(pos)

	def __RefreshScroll(self):
		total_h = 0
		for item in self.quest_category_dict.values():
			total_h += self.LABEL_HEIGHT
			if item.IsOn():
				total_h += item.GetQuestObjectHeight()
		if total_h > self.BOARD_HEIGHT:
			self.diff_height = total_h - self.BOARD_HEIGHT
			self.scroll.SetScrollStep(float(self.SCROLL_STEP) / float(self.diff_height))
			self.scroll.Show()
		else:
			self.diff_height = 0
			self.scroll.SetPos(0)
			self.scroll.Hide()
		self.__ScrollEvent()

	def __Arrange(self):
		y = 0
		for key in sorted(self.quest_category_dict.keys()):
			item = self.quest_category_dict[key]
			item.UpdatePosition(0, y)
			y += self.LABEL_HEIGHT
			if item.IsOn():
				y += item.GetQuestObjectHeight()

	def OpenCategory(self, quest_type, close_all = False):
		if close_all:
			for item in self.quest_category_dict.values():
				item.CloseCategory()
		if quest_type in self.quest_category_dict:
			self.quest_category_dict[quest_type].OpenCategory()

	def CloseCategory(self, quest_type):
		if quest_type in self.quest_category_dict:
			self.quest_category_dict[quest_type].CloseCategory()

class CharacterWindow(ui.ScriptWindow):

	ACTIVE_PAGE_SLOT_COUNT = 8
	SUPPORT_PAGE_SLOT_COUNT = 12

	PAGE_SLOT_COUNT = 12

	PAGE_HORSE = 3

	SKILL_GROUP_NAME_DICT = {}
	STAT_DESCRIPTION = {}
	STAT_ICON_TOOLTIP = {}
	STAT_MINUS_DESCRIPTION = ""

	@staticmethod
	def _RebuildLocaleStrings():
		CharacterWindow.SKILL_GROUP_NAME_DICT = {
			playerSettingModule.JOB_WARRIOR	: { 1 : localeInfo.SKILL_GROUP_WARRIOR_1,	2 : localeInfo.SKILL_GROUP_WARRIOR_2, },
			playerSettingModule.JOB_ASSASSIN	: { 1 : localeInfo.SKILL_GROUP_ASSASSIN_1,	2 : localeInfo.SKILL_GROUP_ASSASSIN_2, },
			playerSettingModule.JOB_SURA		: { 1 : localeInfo.SKILL_GROUP_SURA_1,		2 : localeInfo.SKILL_GROUP_SURA_2, },
			playerSettingModule.JOB_SHAMAN		: { 1 : localeInfo.SKILL_GROUP_SHAMAN_1,	2 : localeInfo.SKILL_GROUP_SHAMAN_2, },
		}
		CharacterWindow.STAT_DESCRIPTION = {
			"HTH" : localeInfo.STAT_TOOLTIP_CON,
			"INT" : localeInfo.STAT_TOOLTIP_INT,
			"STR" : localeInfo.STAT_TOOLTIP_STR,
			"DEX" : localeInfo.STAT_TOOLTIP_DEX,
		}
		CharacterWindow.STAT_ICON_TOOLTIP = {
			"HTH"	: (getattr(localeInfo, "CHARACTER_HTH", "Canlılık (VIT)"), localeInfo.STAT_TOOLTIP_CON),
			"INT"	: (getattr(localeInfo, "CHARACTER_INT", "Zeka (INT)"), localeInfo.STAT_TOOLTIP_INT),
			"STR"	: (getattr(localeInfo, "CHARACTER_STR", "Güç (STR)"), localeInfo.STAT_TOOLTIP_STR),
			"DEX"	: (getattr(localeInfo, "CHARACTER_DEX", "Çeviklik (DEX)"), localeInfo.STAT_TOOLTIP_DEX),
			"HEL"	: ("HP (Hayat Puanı)", "Maksimum HP miktarını gösterir."),
			"SP"	: ("SP (Büyü Puanı)", "Beceriler için gereken maksimum SP miktarını gösterir."),
			"ATT"	: ("Saldırı Değeri", "Fiziksel saldırı gücü aralığını gösterir."),
			"DEF"	: ("Savunma", "Alınan fiziksel hasarı azaltır."),
			"MSPD"	: ("Hareket Hızı", "Karakterin yürüme ve koşma hızını belirler."),
			"ASPD"	: ("Saldırı Hızı", "Silahla yapılan saldırıların hızını belirler."),
			"CSPD"	: ("Büyü Hızı", "Becerilerin bekleme süresini azaltır."),
			"MATT"	: ("Büyülü Saldırı Değeri", "Büyü becerilerinin hasar gücünü belirler."),
			"MDEF"	: ("Büyü Savunması", "Alınan büyü hasarını azaltır."),
			"ER"	: ("Savuşturma Değeri", "Alınan fiziksel hasarı azaltma oranını etkiler."),
		}
		CharacterWindow.STAT_MINUS_DESCRIPTION = localeInfo.STAT_MINUS_DESCRIPTION

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.state = "STATUS"
		self.isLoaded = 0

		self.toolTipSkill = 0
				
		self.__Initialize()
		self.__LoadWindow()

		self.statusPlusCommandDict={
			"HTH" : "/stat ht",
			"INT" : "/stat iq",
			"STR" : "/stat st",
			"DEX" : "/stat dx",
		}
		if getattr(app, "ENABLE_STATUS_UP_RENEWAL", 0):
			self.faststatusPlusCommandDict={
				"HTH" : "/stat ht 10",
				"INT" : "/stat iq 10",
				"STR" : "/stat st 10",
				"DEX" : "/stat dx 10",
			}

		self.statusMinusCommandDict={
			"HTH-" : "/stat- ht",
			"INT-" : "/stat- iq",
			"STR-" : "/stat- st",
			"DEX-" : "/stat- dx",
		}

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __Initialize(self):
		self.refreshToolTip = 0
		self.curSelectedSkillGroup = 0
		self.canUseHorseSkill = -1

		self.toolTip = None
		self.toolTipJob = None
		self.toolTipAlignment = None
		self.toolTipSkill = None

		self.faceImage = None
		self.statusPlusLabel = None
		self.statusPlusValue = None
		self.activeSlot = None
		self.tabDict = None
		self.tabButtonDict = None
		self.pageDict = None
		self.titleBarDict = None
		self.statusPlusButtonDict = None
		self.statusMinusButtonDict = None

		self.skillPageDict = None
		self.questShowingStartIndex = 0
		self.questScrollBar = None
		self.questPageBoardWnd = None
		self.questCategoryGroup = None
		self.skillGroupButton = ()

		self.activeSlot = None
		self.activeSkillPointValue = None
		self.supportSkillPointValue = None
		self.skillGroupButton1 = None
		self.skillGroupButton2 = None
		self.skillGroupButton3 = None

		self.activeSkillGroupName = None

		self.guildNameSlot = None
		self.guildNameValue = None
		self.characterNameSlot = None
		self.characterNameValue = None

		self.emotionToolTip = None
		self.soloEmotionSlot = None
		self.dualEmotionSlot = None

	def Show(self):
		self.__LoadWindow()

		ui.ScriptWindow.Show(self)
		if getattr(app, "ENABLE_DETAILS_UI", 0):
			self.__InitCharacterDetailsUIButton()
			if getattr(self, "chDetailsWnd", None) and getattr(self, "isOpenedDetailsWnd", False):
				self.chDetailsWnd.Show()
		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", 0):
			self.SetTop()
			wndMgr.SetWheelTopWindow(self.hWnd)

	def __LoadScript(self, fileName):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, fileName)	
		
	def __BindObject(self):
		self.toolTip = uiToolTip.ToolTip()
		self.toolTipJob = uiToolTip.ToolTip()
		self.toolTipAlignment = uiToolTip.ToolTip(130)		

		self.faceImage = self.GetChild("Face_Image")

		faceSlot=self.GetChild("Face_Slot")

		self.statusPlusLabel = self.GetChild("Status_Plus_Label")
		self.statusPlusValue = self.GetChild("Status_Plus_Value")		

		self.characterNameSlot = self.GetChild("Character_Name_Slot")			
		self.characterNameValue = self.GetChild("Character_Name")
		self.guildNameSlot = self.GetChild("Guild_Name_Slot")
		self.guildNameValue = self.GetChild("Guild_Name")
		self.characterNameSlot.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowAlignmentToolTip)
		self.characterNameSlot.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideAlignmentToolTip)

		self.activeSlot = self.GetChild("Skill_Active_Slot")
		self.activeSkillPointValue = self.GetChild("Active_Skill_Point_Value")
		self.supportSkillPointValue = self.GetChild("Support_Skill_Point_Value")
		self.skillGroupButton1 = self.GetChild("Skill_Group_Button_1")
		self.skillGroupButton2 = self.GetChild("Skill_Group_Button_2")
		self.skillGroupButton3 = self.GetChild("Skill_Group_Button_3")

		self.activeSkillGroupName = self.GetChild("Active_Skill_Group_Name")

		self.tabDict = {
			"STATUS"	: self.GetChild("Tab_01"),
			"SKILL"		: self.GetChild("Tab_02"),
			"EMOTICON"	: self.GetChild("Tab_03"),
			"QUEST"		: self.GetChild("Tab_04"),
		}

		self.tabButtonDict = {
			"STATUS"	: self.GetChild("Tab_Button_01"),
			"SKILL"		: self.GetChild("Tab_Button_02"),
			"EMOTICON"	: self.GetChild("Tab_Button_03"),
			"QUEST"		: self.GetChild("Tab_Button_04")
		}

		self.pageDict = {
			"STATUS"	: self.GetChild("Character_Page"),
			"SKILL"		: self.GetChild("Skill_Page"),
			"EMOTICON"	: self.GetChild("Emoticon_Page"),
			"QUEST"		: self.GetChild("Quest_Page")
		}

		self.titleBarDict = {
			"STATUS"	: self.GetChild("Character_TitleBar"),
			"SKILL"		: self.GetChild("Skill_TitleBar"),
			"EMOTICON"	: self.GetChild("Emoticon_TitleBar"),
			"QUEST"		: self.GetChild("Quest_TitleBar")
		}

		self.statusPlusButtonDict = {
			"HTH"		: self.GetChild("HTH_Plus"),
			"INT"		: self.GetChild("INT_Plus"),
			"STR"		: self.GetChild("STR_Plus"),
			"DEX"		: self.GetChild("DEX_Plus"),
		}

		self.statusMinusButtonDict = {
			"HTH-"		: self.GetChild("HTH_Minus"),
			"INT-"		: self.GetChild("INT_Minus"),
			"STR-"		: self.GetChild("STR_Minus"),
			"DEX-"		: self.GetChild("DEX_Minus"),
		}

		self.statIconDict = {
			"HTH"		: self.GetChild("HTH_IMG"),
			"INT"		: self.GetChild("INT_IMG"),
			"STR"		: self.GetChild("STR_IMG"),
			"DEX"		: self.GetChild("DEX_IMG"),
			"HEL"		: self.GetChild("HEL_IMG"),
			"SP"		: self.GetChild("SP_IMG"),
			"ATT"		: self.GetChild("ATT_IMG"),
			"DEF"		: self.GetChild("DEF_IMG"),
			"MSPD"		: self.GetChild("MSPD_IMG"),
			"ASPD"		: self.GetChild("ASPD_IMG"),
			"CSPD"		: self.GetChild("CSPD_IMG"),
			"MATT"		: self.GetChild("MATT_IMG"),
			"MDEF"		: self.GetChild("MDEF_IMG"),
			"ER"		: self.GetChild("ER_IMG"),
		}
		for (statKey, statIcon) in list(self.statIconDict.items()):
			statIcon.eventDict["MOUSE_OVER_IN"] = lambda key=statKey: self.__ShowStatIconToolTip(key)
			statIcon.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideStatIconToolTip)

		self.skillPageDict = {
			"ACTIVE" : self.GetChild("Skill_Active_Slot"),
			"SUPPORT" : self.GetChild("Skill_ETC_Slot"),
			"HORSE" : self.GetChild("Skill_Active_Slot"),
		}

		self.skillPageStatDict = {
			"SUPPORT"	: player.SKILL_SUPPORT,
			"ACTIVE"	: player.SKILL_ACTIVE,
			"HORSE"		: player.SKILL_HORSE,
		}

		self.skillGroupButton = (
			self.GetChild("Skill_Group_Button_1"),
			self.GetChild("Skill_Group_Button_2"),
			self.GetChild("Skill_Group_Button_3"),
		)

		global SHOW_ONLY_ACTIVE_SKILL
		global HIDE_SUPPORT_SKILL_POINT

		if SHOW_ONLY_ACTIVE_SKILL or HIDE_SUPPORT_SKILL_POINT:	
			self.GetChild("Support_Skill_Point_Label").Hide()

		self.soloEmotionSlot = self.GetChild("SoloEmotionSlot")
		self.dualEmotionSlot = self.GetChild("DualEmotionSlot")
		self.__SetEmotionSlot()

		self.questScrollBar = self.GetChild("Quest_ScrollBar")
		self.questPageBoardWnd = self.GetChild("quest_object_board_window")
		self.questCategoryGroup = QuestCategoryGroup(self.questPageBoardWnd, self.questScrollBar)

		if getattr(app, "ENABLE_DETAILS_UI", 0):
			self.MainBoard = self.GetChild("board")
			self.ExpandBtn = ui.MakeButton(self.MainBoard, 240, 120, "", "d:/ymir work/ui/game/belt_inventory/", "btn_minimize_normal.tga", "btn_minimize_over.tga", "btn_minimize_down.tga")
			self.ExpandBtn.SetEvent(ui.__mem_func__(self.__ClickExpandButton))
			self.MinimizeBtn = ui.MakeButton(self.MainBoard, 240, 120, "", "d:/ymir work/ui/game/belt_inventory/", "btn_expand_normal.tga", "btn_expand_over.tga", "btn_expand_down.tga")
			self.MinimizeBtn.SetEvent(ui.__mem_func__(self.__ClickMinimizeButton))

	def __SetSkillSlotEvent(self):
		for skillPageValue in list(self.skillPageDict.values()):
			skillPageValue.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			skillPageValue.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectSkill))
			skillPageValue.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptySlot))
			skillPageValue.SetUnselectItemSlotEvent(ui.__mem_func__(self.ClickSkillSlot))
			skillPageValue.SetUseSlotEvent(ui.__mem_func__(self.ClickSkillSlot))
			skillPageValue.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
			skillPageValue.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))
			skillPageValue.SetPressedSlotButtonEvent(ui.__mem_func__(self.OnPressedSlotButton))
			skillPageValue.AppendSlotButton("d:/ymir work/ui/game/windows/btn_plus_up.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_over.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_down.sub")

	def __SetEmotionSlot(self):
		self.emotionToolTip = uiToolTip.ToolTip()

		for slot in (self.soloEmotionSlot, self.dualEmotionSlot):
			slot.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			slot.SetSelectItemSlotEvent(ui.__mem_func__(self.__SelectEmotion))
			slot.SetUnselectItemSlotEvent(ui.__mem_func__(self.__ClickEmotionSlot))
			slot.SetUseSlotEvent(ui.__mem_func__(self.__ClickEmotionSlot))
			slot.SetOverInItemEvent(ui.__mem_func__(self.__OverInEmotion))
			slot.SetOverOutItemEvent(ui.__mem_func__(self.__OverOutEmotion))
			slot.AppendSlotButton("d:/ymir work/ui/game/windows/btn_plus_up.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_over.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_down.sub")

		for slotIdx, datadict in list(emotion.EMOTION_DICT.items()):
			emotionIdx = slotIdx

			slot = self.soloEmotionSlot

			if slotIdx > 50:
				slot = self.dualEmotionSlot

			slot.SetEmotionSlot(slotIdx, emotionIdx)
			slot.SetCoverButton(slotIdx)

	def __SelectEmotion(self, slotIndex):
		if not slotIndex in emotion.EMOTION_DICT:
			return

		if app.IsPressed(app.DIK_LCONTROL):
			player.RequestAddToEmptyLocalQuickSlot(player.SLOT_TYPE_EMOTION, slotIndex)

			return

		mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_EMOTION, slotIndex, slotIndex)

	def __ClickEmotionSlot(self, slotIndex):
		print("click emotion")

		if not slotIndex in emotion.EMOTION_DICT:
			return

		print("check acting")

		if player.IsActingEmotion():
			return

		command = emotion.EMOTION_DICT[slotIndex]["command"]
		print(("command", command))

		if slotIndex > 50:
			vid = player.GetTargetVID()

			if 0 == vid or vid == player.GetMainCharacterIndex() or chr.IsNPC(vid) or chr.IsEnemy(vid):
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.EMOTION_CHOOSE_ONE)
				return

			command += " " + chr.GetNameByVID(vid)

		print(("send_command", command))
		net.SendChatPacket(command)

	def ActEmotion(self, emotionIndex):
		self.__ClickEmotionSlot(emotionIndex)

	def __OverInEmotion(self, slotIndex):
		if self.emotionToolTip:

			if not slotIndex in emotion.EMOTION_DICT:
				return

			self.emotionToolTip.ClearToolTip()
			self.emotionToolTip.SetTitle(emotion.EMOTION_DICT[slotIndex]["name"])
			self.emotionToolTip.AlignHorizonalCenter()
			self.emotionToolTip.ShowToolTip()

	def __OverOutEmotion(self):
		if self.emotionToolTip:
			self.emotionToolTip.HideToolTip()

	def __BindEvent(self):
		for i in range(len(self.skillGroupButton)):
			self.skillGroupButton[i].SetEvent(lambda arg=i: self.__SelectSkillGroup(arg))

		self.RefreshQuest()
		self.__HideJobToolTip()

		for (tabKey, tabButton) in list(self.tabButtonDict.items()):
			tabButton.SetEvent(ui.__mem_func__(self.__OnClickTabButton), tabKey)

		for (statusPlusKey, statusPlusButton) in list(self.statusPlusButtonDict.items()):
			statusPlusButton.SAFE_SetEvent(self.__OnClickStatusPlusButton, statusPlusKey)
			statusPlusButton.ShowToolTip = lambda arg=statusPlusKey: self.__OverInStatButton(arg)
			statusPlusButton.HideToolTip = lambda arg=statusPlusKey: self.__OverOutStatButton()

		for (statusMinusKey, statusMinusButton) in list(self.statusMinusButtonDict.items()):
			statusMinusButton.SAFE_SetEvent(self.__OnClickStatusMinusButton, statusMinusKey)
			statusMinusButton.ShowToolTip = lambda arg=statusMinusKey: self.__OverInStatMinusButton(arg)
			statusMinusButton.HideToolTip = lambda arg=statusMinusKey: self.__OverOutStatMinusButton()

		for titleBarValue in list(self.titleBarDict.values()):
			if getattr(app, "ENABLE_DETAILS_UI", 0):
				titleBarValue.SetCloseEvent(ui.__mem_func__(self.Close))
			else:
				titleBarValue.SetCloseEvent(ui.__mem_func__(self.Hide))

		# Quest renewal uses QuestObject click handler

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			if app.IsRTL():
				self.__LoadScript(uiScriptLocale.LOCALE_UISCRIPT_PATH + "CharacterWindow.py")
			else:
				self.__LoadScript("UIScript/CharacterWindow.py")

			self.__BindObject()
			self.__BindEvent()
		except:
			import exception
			exception.Abort("CharacterWindow.__LoadWindow")

		#self.tabButtonDict["EMOTICON"].Disable()
		self.SetState("STATUS")

	def Destroy(self):
		self.ClearDictionary()

		self.__Initialize()

	def Close(self):
		if 0 != self.toolTipSkill:
			self.toolTipSkill.Hide()

		if getattr(app, "ENABLE_DETAILS_UI", 0):
			if getattr(self, "chDetailsWnd", None) and self.chDetailsWnd.IsShow():
				self.chDetailsWnd.Hide()

		self.Hide()
		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", 0):
			wndMgr.ClearWheelTopWindow()

	def OnTop(self):
		if getattr(app, "ENABLE_DETAILS_UI", 0) and getattr(self, "chDetailsWnd", None):
			self.chDetailsWnd.SetTop()

	def Hide(self):
		if getattr(app, "ENABLE_DETAILS_UI", 0) and getattr(self, "chDetailsWnd", None):
			self.isOpenedDetailsWnd = self.chDetailsWnd.IsShow()
			self.chDetailsWnd.Close()
		wndMgr.Hide(self.hWnd)

	def __InitCharacterDetailsUIButton(self):
		if getattr(self, "ExpandBtn", None):
			self.ExpandBtn.Show()
		if getattr(self, "MinimizeBtn", None):
			self.MinimizeBtn.Hide()

	def __ClickExpandButton(self):
		if not getattr(self, "chDetailsWnd", None):
			import uiCharacterDetails
			self.chDetailsWnd = uiCharacterDetails.CharacterDetailsUI(self)
		self.chDetailsWnd.Show()
		x, y = self.GetGlobalPosition()
		self.chDetailsWnd.AdjustPosition(x, y)
		self.ExpandBtn.Hide()
		self.MinimizeBtn.Show()

	def __ClickMinimizeButton(self):
		if getattr(self, "chDetailsWnd", None):
			self.chDetailsWnd.Hide()
		self.MinimizeBtn.Hide()
		self.ExpandBtn.Show()

	def OnCloseDetailsWindow(self):
		self.isOpenedDetailsWnd = False
		if getattr(self, "MinimizeBtn", None):
			self.MinimizeBtn.Hide()
		if getattr(self, "ExpandBtn", None):
			self.ExpandBtn.Show()

	def OnMoveWindow(self, x, y):
		if getattr(app, "ENABLE_DETAILS_UI", 0) and getattr(self, "chDetailsWnd", None):
			self.chDetailsWnd.AdjustPosition(x, y)

	def SetSkillToolTip(self, toolTipSkill):
		self.toolTipSkill = toolTipSkill

	def SetQuestLetterList(self, questLetterList):
		self.questLetterList = questLetterList

	def SetQuestLetterGetter(self, getter):
		self.questLetterGetter = getter

	def __OnClickStatusPlusButton(self, statusKey):
		try:
			if getattr(app, "ENABLE_STATUS_UP_RENEWAL", 0) and app.IsPressed(app.DIK_LCONTROL):
				statusPlusCommand=self.faststatusPlusCommandDict[statusKey]
			else:
				statusPlusCommand=self.statusPlusCommandDict[statusKey]
			net.SendChatPacket(statusPlusCommand)
		except KeyError as msg:
			dbg.TraceError("CharacterWindow.__OnClickStatusPlusButton KeyError: %s", msg)

	def __OnClickStatusMinusButton(self, statusKey):
		try:
			statusMinusCommand=self.statusMinusCommandDict[statusKey]
			net.SendChatPacket(statusMinusCommand)
		except KeyError as msg:
			dbg.TraceError("CharacterWindow.__OnClickStatusMinusButton KeyError: %s", msg)


	def __OnClickTabButton(self, stateKey):
		self.SetState(stateKey)

	def SetState(self, stateKey):
		
		self.state = stateKey

		for (tabKey, tabButton) in list(self.tabButtonDict.items()):
			if stateKey!=tabKey:
				tabButton.SetUp()

		for tabValue in list(self.tabDict.values()):
			tabValue.Hide()

		for pageValue in list(self.pageDict.values()):
			pageValue.Hide()

		for titleBarValue in list(self.titleBarDict.values()):
			titleBarValue.Hide()

		self.titleBarDict[stateKey].Show()
		self.tabDict[stateKey].Show()
		self.pageDict[stateKey].Show()
		if stateKey == "QUEST":
			self.RefreshQuest()
		

	def GetState(self):
		return self.state

	def __GetTotalAtkText(self):
		minAtk=player.GetStatus(player.ATT_MIN)
		maxAtk=player.GetStatus(player.ATT_MAX)
		atkBonus=player.GetStatus(player.ATT_BONUS)
		attackerBonus=player.GetStatus(player.ATTACKER_BONUS)

		if minAtk==maxAtk:
			return "%d" % (minAtk+atkBonus+attackerBonus)
		else:
			return "%d-%d" % (minAtk+atkBonus+attackerBonus, maxAtk+atkBonus+attackerBonus)

	def __GetTotalMagAtkText(self):
		minMagAtk=player.GetStatus(player.MAG_ATT)+player.GetStatus(player.MIN_MAGIC_WEP)
		maxMagAtk=player.GetStatus(player.MAG_ATT)+player.GetStatus(player.MAX_MAGIC_WEP)

		if minMagAtk==maxMagAtk:
			return "%d" % (minMagAtk)
		else:
			return "%d-%d" % (minMagAtk, maxMagAtk)

	def __GetTotalDefText(self):
		defValue=player.GetStatus(player.DEF_GRADE)
		if constInfo.ADD_DEF_BONUS_ENABLE:
			defValue+=player.GetStatus(player.DEF_BONUS)
		return "%d" % (defValue)
	
	def RefreshStatus(self):
		if self.isLoaded==0:
			return

		try:
			self.GetChild("Level_Value").SetText(str(player.GetStatus(player.LEVEL)))
			self.GetChild("Exp_Value").SetText(str(unsigned32(player.GetEXP())))
			self.GetChild("RestExp_Value").SetText(str(unsigned32(player.GetStatus(player.NEXT_EXP)) - unsigned32(player.GetStatus(player.EXP))))
			self.GetChild("HP_Value").SetText(str(player.GetStatus(player.HP)) + '/' + str(player.GetStatus(player.MAX_HP)))
			self.GetChild("SP_Value").SetText(str(player.GetStatus(player.SP)) + '/' + str(player.GetStatus(player.MAX_SP)))

			self.GetChild("STR_Value").SetText(str(player.GetStatus(player.ST)))
			self.GetChild("DEX_Value").SetText(str(player.GetStatus(player.DX)))
			self.GetChild("HTH_Value").SetText(str(player.GetStatus(player.HT)))
			self.GetChild("INT_Value").SetText(str(player.GetStatus(player.IQ)))

			self.GetChild("ATT_Value").SetText(self.__GetTotalAtkText())
			self.GetChild("DEF_Value").SetText(self.__GetTotalDefText())

			self.GetChild("MATT_Value").SetText(self.__GetTotalMagAtkText())
			#self.GetChild("MATT_Value").SetText(str(player.GetStatus(player.MAG_ATT)))

			self.GetChild("MDEF_Value").SetText(str(player.GetStatus(player.MAG_DEF)))
			self.GetChild("ASPD_Value").SetText(str(player.GetStatus(player.ATT_SPEED)))
			self.GetChild("MSPD_Value").SetText(str(player.GetStatus(player.MOVING_SPEED)))
			self.GetChild("CSPD_Value").SetText(str(player.GetStatus(player.CASTING_SPEED)))
			self.GetChild("ER_Value").SetText(str(player.GetStatus(player.EVADE_RATE)))

		except:
			#import exception
			#exception.Abort("CharacterWindow.RefreshStatus.BindObject")
			## Prevents game crash
			pass

		self.__RefreshStatusPlusButtonList()
		self.__RefreshStatusMinusButtonList()
		self.RefreshAlignment()

		if self.refreshToolTip:
			self.refreshToolTip()
		if getattr(app, "ENABLE_DETAILS_UI", 0) and getattr(self, "chDetailsWnd", None) and self.chDetailsWnd.IsShow():
			self.chDetailsWnd.RefreshLabel()

	def __RefreshStatusPlusButtonList(self):
		if self.isLoaded==0:
			return

		statusPlusPoint=player.GetStatus(player.STAT)

		if statusPlusPoint>0:
			self.statusPlusValue.SetText(str(statusPlusPoint))
			self.statusPlusLabel.Show()
			self.ShowStatusPlusButtonList()
		else:
			self.statusPlusValue.SetText(str(0))
			self.statusPlusLabel.Hide()
			self.HideStatusPlusButtonList()

	def __RefreshStatusMinusButtonList(self):
		if self.isLoaded==0:
			return

		statusMinusPoint=self.__GetStatMinusPoint()

		if statusMinusPoint>0:
			self.__ShowStatusMinusButtonList()
		else:
			self.__HideStatusMinusButtonList()

	def RefreshAlignment(self):
		point, grade = player.GetAlignmentData()

		import colorInfo
		COLOR_DICT = {	0 : colorInfo.TITLE_RGB_GOOD_4,
						1 : colorInfo.TITLE_RGB_GOOD_3,
						2 : colorInfo.TITLE_RGB_GOOD_2,
						3 : colorInfo.TITLE_RGB_GOOD_1,
						4 : colorInfo.TITLE_RGB_NORMAL,
						5 : colorInfo.TITLE_RGB_EVIL_1,
						6 : colorInfo.TITLE_RGB_EVIL_2,
						7 : colorInfo.TITLE_RGB_EVIL_3,
						8 : colorInfo.TITLE_RGB_EVIL_4,
						9 : colorInfo.TITLE_RGB_GOOD_5,
						10 : colorInfo.TITLE_RGB_GOOD_6,
						11 : colorInfo.TITLE_RGB_GOOD_7,
						12 : colorInfo.TITLE_RGB_GOOD_8, }
		colorList = COLOR_DICT.get(grade, colorInfo.TITLE_RGB_NORMAL)
		gradeColor = ui.GenerateColor(colorList[0], colorList[1], colorList[2])

		self.toolTipAlignment.ClearToolTip()
		self.toolTipAlignment.AutoAppendTextLine(localeInfo.TITLE_NAME_LIST[grade], gradeColor)
		self.toolTipAlignment.AutoAppendTextLine(localeInfo.ALIGNMENT_NAME + ": " + str(point))

		bonusColor = ui.GenerateColor(140, 235, 140)
		nextColor = ui.GenerateColor(180, 180, 180)
		if point >= 100000:
			bonus = (20, 100, 3000)
			nextTier = None
		elif point >= 75000:
			bonus = (15, 75, 2000)
			nextTier = 100000
		elif point >= 50000:
			bonus = (10, 50, 1500)
			nextTier = 75000
		elif point >= 25000:
			bonus = (7, 30, 1000)
			nextTier = 50000
		elif point >= 12000:
			bonus = (4, 15, 500)
			nextTier = 25000
		else:
			bonus = None
			nextTier = 12000

		if bonus:
			self.toolTipAlignment.AppendSpace(5)
			self.toolTipAlignment.AutoAppendTextLine("Canavarlara karşı güçlü: +%%%d" % bonus[0], bonusColor)
			self.toolTipAlignment.AutoAppendTextLine("Saldırı Değeri: +%d" % bonus[1], bonusColor)
			self.toolTipAlignment.AutoAppendTextLine("Max. HP: +%d" % bonus[2], bonusColor)
		if nextTier:
			self.toolTipAlignment.AppendSpace(3)
			self.toolTipAlignment.AutoAppendTextLine("Sonraki kademe: %d" % nextTier, nextColor)

		self.toolTipAlignment.AlignHorizonalCenter()

	def __ShowStatusMinusButtonList(self):
		for (stateMinusKey, statusMinusButton) in list(self.statusMinusButtonDict.items()):
			statusMinusButton.Show()

	def __HideStatusMinusButtonList(self):
		for (stateMinusKey, statusMinusButton) in list(self.statusMinusButtonDict.items()):
			statusMinusButton.Hide()

	def ShowStatusPlusButtonList(self):
		for (statePlusKey, statusPlusButton) in list(self.statusPlusButtonDict.items()):
			statusPlusButton.Show()

	def HideStatusPlusButtonList(self):
		for (statePlusKey, statusPlusButton) in list(self.statusPlusButtonDict.items()):
			statusPlusButton.Hide()

	def SelectSkill(self, skillSlotIndex):
		mouseController = mouseModule.mouseController

		if False == mouseController.isAttached():
			srcSlotIndex = self.__RealSkillSlotToSourceSlot(skillSlotIndex)
			selectedSkillIndex = player.GetSkillIndex(srcSlotIndex)

			if skill.CanUseSkill(selectedSkillIndex):
				if app.IsPressed(app.DIK_LCONTROL):
					player.RequestAddToEmptyLocalQuickSlot(player.SLOT_TYPE_SKILL, srcSlotIndex)

					return

				mouseController.AttachObject(self, player.SLOT_TYPE_SKILL, srcSlotIndex, selectedSkillIndex)

		else:
			mouseController.DeattachObject()

	def SelectEmptySlot(self, SlotIndex):
		mouseModule.mouseController.DeattachObject()

	## ToolTip
	def OverInItem(self, slotNumber):
		if mouseModule.mouseController.isAttached():
			return

		if 0 == self.toolTipSkill:
			return

		srcSlotIndex = self.__RealSkillSlotToSourceSlot(slotNumber)
		skillIndex = player.GetSkillIndex(srcSlotIndex)
		skillLevel = player.GetSkillLevel(srcSlotIndex)
		skillGrade = player.GetSkillGrade(srcSlotIndex)
		skillType = skill.GetSkillType(skillIndex)

		## ACTIVE
		if skill.SKILL_TYPE_ACTIVE == skillType:
			overInSkillGrade = self.__GetSkillGradeFromSlot(slotNumber)

			if overInSkillGrade == skill.SKILL_GRADE_COUNT-1 and skillGrade == skill.SKILL_GRADE_COUNT:
				self.toolTipSkill.SetSkillNew(srcSlotIndex, skillIndex, skillGrade, skillLevel)
			elif overInSkillGrade == skillGrade:
				self.toolTipSkill.SetSkillNew(srcSlotIndex, skillIndex, overInSkillGrade, skillLevel)
			else:
				self.toolTipSkill.SetSkillOnlyName(srcSlotIndex, skillIndex, overInSkillGrade)

		else:
			self.toolTipSkill.SetSkillNew(srcSlotIndex, skillIndex, skillGrade, skillLevel)

	def OverOutItem(self):
		if 0 != self.toolTipSkill:
			self.toolTipSkill.HideToolTip()

	## Quest Renewal
	def RefreshQuest(self, quest_type=None, quest_index=None):
		if self.isLoaded == 0 or not self.questCategoryGroup:
			return
		try:
			if quest_index is not None:
				data = quest.GetQuestData(quest_index)
				if len(data) == 6:
					(qt, is_confirmed, quest_name, quest_icon, quest_counter_name, quest_counter_value) = data
					(last_clock_name, last_clock_time) = quest.GetQuestLastTime(quest_index)
					self.questCategoryGroup.ReplaceQuest(qt, quest_index, is_confirmed, [quest_name, [last_clock_name, last_clock_time], [quest_counter_name, quest_counter_value]])
					return
		except Exception:
			pass

		self.questCategoryGroup.ClearAll()
		seenNames = set()
		qcount = quest.GetQuestCount()
		for i in range(qcount):
			try:
				qidx = quest.GetQuestIndex(i)
				(quest_name, quest_icon, quest_counter_name, quest_counter_value) = quest.GetQuestData(i)
				(last_clock_name, last_clock_time) = quest.GetQuestLastTime(i)
				qt = _ClassifyQuestType(quest_name)
				seenNames.add((quest_name or "").strip().lower())
				self.questCategoryGroup.ReplaceQuest(qt, qidx, False, [quest_name, [last_clock_name, last_clock_time], [quest_counter_name, quest_counter_value]], False)
			except Exception:
				continue

		letterGetter = getattr(self, "questLetterGetter", None)
		if letterGetter:
			try:
				letterList = letterGetter()
			except Exception:
				letterList = getattr(self, "questLetterList", None)
		else:
			letterList = getattr(self, "questLetterList", None)
		if letterList:
			for btn in list(letterList):
				try:
					bname = getattr(btn, "name", "") or ""
					bidx = getattr(btn, "index", None)
					if bidx is None or not bname:
						continue
					keyName = bname.strip().lower()
					if keyName in seenNames:
						continue
					seenNames.add(keyName)
					qt = _ClassifyQuestType(bname)
					self.questCategoryGroup.ReplaceQuest(qt, bidx, False, [bname, ["", 0]], True)
				except Exception as e:
					import dbg
					dbg.TraceError("RefreshQuest letter error: %s" % str(e))
					continue

	def DeleteQuest(self, quest_type, quest_index):
		if self.questCategoryGroup:
			self.questCategoryGroup.DeleteQuest(quest_type, quest_index)

	def OpenQuestCategory(self, quest_type, close_all = False):
		if self.questCategoryGroup:
			self.questCategoryGroup.OpenCategory(quest_type, close_all)

	def __UpdateQuestClock(self):
		pass

	def __GetStatMinusPoint(self):
		POINT_STAT_RESET_COUNT = 112

		return player.GetStatus(POINT_STAT_RESET_COUNT)

	def __OverInStatMinusButton(self, stat):
		try:
			self.__ShowStatToolTip(self.STAT_MINUS_DESCRIPTION[stat] % self.__GetStatMinusPoint())
		except KeyError:
			pass

		self.refreshToolTip = lambda arg=stat: self.__OverInStatMinusButton(arg) 

	def __OverOutStatMinusButton(self):
		self.__HideStatToolTip()
		self.refreshToolTip = 0

	def __OverInStatButton(self, stat):	
		try:
			if getattr(app, "ENABLE_STATUS_UP_RENEWAL", 0):
				self.toolTip.ClearToolTip()
				self.toolTip.AppendTextLine(self.STAT_DESCRIPTION[stat])
				self.toolTip.AppendTextLine("|Eemoji/key_ctrl|e + |Eemoji/key_lclick|e ile +10 statü ver")
				self.toolTip.Show()
			else:
				self.__ShowStatToolTip(self.STAT_DESCRIPTION[stat])
		except KeyError:
			pass

	def __OverOutStatButton(self):
		self.__HideStatToolTip()

	def __ShowStatToolTip(self, statDesc):
		self.toolTip.ClearToolTip()
		self.toolTip.AppendTextLine(statDesc)
		self.toolTip.Show()

	def __HideStatToolTip(self):
		self.toolTip.Hide()

	def OnPressEscapeKey(self):
		self.Close()

		return True

	def OnUpdate(self):
		self.__UpdateQuestClock()

	## Skill Process
	def __RefreshSkillPage(self, name, slotCount):
		global SHOW_LIMIT_SUPPORT_SKILL_LIST

		skillPage = self.skillPageDict[name]
		startSlotIndex = skillPage.GetStartIndex()

		if "ACTIVE" == name:
			if self.PAGE_HORSE == self.curSelectedSkillGroup:
				startSlotIndex += slotCount

		getSkillType = skill.GetSkillType
		getSkillIndex = player.GetSkillIndex
		getSkillGrade = player.GetSkillGrade
		getSkillLevel = player.GetSkillLevel
		getSkillLevelUpPoint = skill.GetSkillLevelUpPoint
		getSkillMaxLevel = skill.GetSkillMaxLevel

		for i in range(slotCount + 1):
			slotIndex = i + startSlotIndex
			skillIndex = getSkillIndex(slotIndex)

			for j in range(skill.SKILL_GRADE_COUNT):
				skillPage.ClearSlot(self.__GetRealSkillSlot(j, i))

			if 0 == skillIndex:
				continue

			skillGrade = getSkillGrade(slotIndex)
			skillLevel = getSkillLevel(slotIndex)
			skillType = getSkillType(skillIndex)

			## Horse riding skill exception handling
			if player.SKILL_INDEX_RIDING == skillIndex:
				if 1 == skillGrade:
					skillLevel += 19
				elif 2 == skillGrade:
					skillLevel += 29
				elif 3 == skillGrade:
					skillLevel = 40

				skillPage.SetSkillSlotNew(slotIndex, skillIndex, max(skillLevel - 1, 0), skillLevel)
				skillPage.SetSlotCount(slotIndex, skillLevel)

			## ACTIVE
			elif skill.SKILL_TYPE_ACTIVE == skillType:
				for j in range(skill.SKILL_GRADE_COUNT):
					realSlotIndex = self.__GetRealSkillSlot(j, slotIndex)

					skillPage.SetSkillSlotNew(realSlotIndex, skillIndex, j, skillLevel)
					skillPage.SetCoverButton(realSlotIndex)

					if (skillGrade == skill.SKILL_GRADE_COUNT) and j == (skill.SKILL_GRADE_COUNT - 1):
						skillPage.SetSlotCountNew(realSlotIndex, skillGrade, skillLevel)
					elif (not self.__CanUseSkillNow()) or (skillGrade != j):
						skillPage.SetSlotCount(realSlotIndex, 0)
						skillPage.DisableCoverButton(realSlotIndex)

						if not player.IsSkillActive(slotIndex):
							skillPage.DeactivateSlot(realSlotIndex)

						if player.IsSkillCoolTime(slotIndex) and skillGrade != j:
							skillPage.TransferSlotCoolTime(realSlotIndex, self.__GetRealSkillSlot(skillGrade, i))
						else:
							self.SkillClearCoolTime(realSlotIndex)
					else:
						skillPage.SetSlotCountNew(realSlotIndex, skillGrade, skillLevel)

					# Check if this is the active slot
					# Grade 3 appears in slot 2, so check both conditions
					isActiveSlot = (skillGrade == j) or ((skillGrade == skill.SKILL_GRADE_COUNT) and j == (skill.SKILL_GRADE_COUNT - 1))
					
					if player.IsSkillActive(slotIndex) and isActiveSlot:
						skillPage.ActivateSlot(realSlotIndex)
					else:
						skillPage.DeactivateSlot(realSlotIndex)
			else:
				if not SHOW_LIMIT_SUPPORT_SKILL_LIST or skillIndex in SHOW_LIMIT_SUPPORT_SKILL_LIST:
					realSlotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)

					skillPage.SetSkillSlot(realSlotIndex, skillIndex, skillLevel)
					skillPage.SetSlotCountNew(realSlotIndex, skillGrade, skillLevel)

					if skill.CanUseSkill(skillIndex):
						skillPage.SetCoverButton(realSlotIndex)

					# Clear storage for horse skills at level 0 BEFORE restore runs
					if skillType == skill.SKILL_TYPE_HORSE and skillLevel == 0:
						player.ResetHorseSkillCoolTime(skillIndex, realSlotIndex)
						skillPage.SetSlotCoolTime(realSlotIndex, 0)

					if player.IsSkillActive(slotIndex):
						skillPage.ActivateSlot(realSlotIndex)
					else:
						skillPage.DeactivateSlot(realSlotIndex)

			skillPage.RefreshSlot()

		self.__RestoreSlotCoolTime(skillPage)

	def __RestoreSlotCoolTime(self, skillPage):
		restoreType = skill.SKILL_TYPE_NONE

		if self.PAGE_HORSE == self.curSelectedSkillGroup:
			restoreType = skill.SKILL_TYPE_HORSE
		else:
			restoreType = skill.SKILL_TYPE_ACTIVE

		skillPage.RestoreSlotCoolTime(restoreType)

	def __ClearHorseSkillQuickSlots(self):
		HORSE_SKILL_SET = (137, 138, 139, 140)

		quick_slot_per_page = 8   # two quick_slot windows * 4 slots
		quick_page_count = 4      # matches QUICKPAGE_NUMBER_FILENAME
		current_page = player.GetQuickPage()

		for page in range(quick_page_count):
			player.SetQuickPage(page)

			for local_slot in range(quick_slot_per_page):
				slotType, position = player.GetLocalQuickSlot(local_slot)

				if slotType != player.SLOT_TYPE_SKILL:
					continue

				skillIndex = player.GetSkillIndex(position)

				if skillIndex in HORSE_SKILL_SET:
					player.RequestDeleteGlobalQuickSlot(page * quick_slot_per_page + local_slot)

		player.SetQuickPage(current_page)

	def RefreshSkill(self):
		if self.isLoaded == 0:
			return

		if self.__IsChangedHorseRidingSkillLevel():
			if not self.__CanUseHorseSkill():
				if self.curSelectedSkillGroup == self.PAGE_HORSE:
					self.__SelectSkillGroup(0)  # fall back to first active tab

				self.__ClearHorseSkillQuickSlots()  # remove horse skills from taskbar

			self.RefreshCharacter()

			return

		global SHOW_ONLY_ACTIVE_SKILL

		if SHOW_ONLY_ACTIVE_SKILL:
			self.__RefreshSkillPage("ACTIVE", self.ACTIVE_PAGE_SLOT_COUNT)
		else:
			self.__RefreshSkillPage("ACTIVE", self.ACTIVE_PAGE_SLOT_COUNT)
			self.__RefreshSkillPage("SUPPORT", self.SUPPORT_PAGE_SLOT_COUNT)

		self.RefreshSkillPlusButtonList()

	def CanShowPlusButton(self, skillIndex, skillLevel, curStatPoint):

		## Check if skill exists
		if 0 == skillIndex:
			return False

		## Check if skill can be leveled up
		if not skill.CanLevelUpSkill(skillIndex, skillLevel):
			return False

		return True

	def __RefreshSkillPlusButton(self, name):
		global HIDE_SUPPORT_SKILL_POINT

		if HIDE_SUPPORT_SKILL_POINT and "SUPPORT" == name:
			return

		slotWindow = self.skillPageDict[name]
		slotWindow.HideAllSlotButton()

		slotStatType = self.skillPageStatDict[name]

		if 0 == slotStatType:
			return

		statPoint = player.GetStatus(slotStatType)
		startSlotIndex = slotWindow.GetStartIndex()

		if "HORSE" == name:
			startSlotIndex += self.ACTIVE_PAGE_SLOT_COUNT

		if statPoint > 0:
			for i in range(self.PAGE_SLOT_COUNT):
				slotIndex = i + startSlotIndex
				skillIndex = player.GetSkillIndex(slotIndex)
				skillGrade = player.GetSkillGrade(slotIndex)
				skillLevel = player.GetSkillLevel(slotIndex)

				if skillIndex == 0:
					continue
				if skillGrade != 0:
					continue

				if name == "HORSE":
					if player.GetStatus(player.LEVEL) >= skill.GetSkillLevelLimit(skillIndex):
						if skillLevel < 20:
							slotWindow.ShowSlotButton(self.__GetETCSkillRealSlotIndex(slotIndex))

				else:
					if "SUPPORT" == name:
						if not SHOW_LIMIT_SUPPORT_SKILL_LIST or skillIndex in SHOW_LIMIT_SUPPORT_SKILL_LIST:
							if self.CanShowPlusButton(skillIndex, skillLevel, statPoint):
								slotWindow.ShowSlotButton(slotIndex)
					else:
						if self.CanShowPlusButton(skillIndex, skillLevel, statPoint):
							slotWindow.ShowSlotButton(slotIndex)
					

	def RefreshSkillPlusButtonList(self):
		if self.isLoaded==0:
			return

		self.RefreshSkillPlusPointLabel()

		if not self.__CanUseSkillNow():
			return

		try:
			if self.PAGE_HORSE == self.curSelectedSkillGroup:
				self.__RefreshSkillPlusButton("HORSE")
			else:
				self.__RefreshSkillPlusButton("ACTIVE")

			self.__RefreshSkillPlusButton("SUPPORT")

		except:
			import exception

			exception.Abort("CharacterWindow.RefreshSkillPlusButtonList.BindObject")

	def RefreshSkillPlusPointLabel(self):
		if self.isLoaded==0:
			return

		if self.PAGE_HORSE == self.curSelectedSkillGroup:
			activeStatPoint = player.GetStatus(player.SKILL_HORSE)
			self.activeSkillPointValue.SetText(str(activeStatPoint))

		else:
			activeStatPoint = player.GetStatus(player.SKILL_ACTIVE)
			self.activeSkillPointValue.SetText(str(activeStatPoint))

		supportStatPoint = max(0, player.GetStatus(player.SKILL_SUPPORT))
		self.supportSkillPointValue.SetText(str(supportStatPoint))

	## Skill Level Up Button
	def OnPressedSlotButton(self, slotNumber):
		srcSlotIndex = self.__RealSkillSlotToSourceSlot(slotNumber)

		skillIndex = player.GetSkillIndex(srcSlotIndex)
		curLevel = player.GetSkillLevel(srcSlotIndex)
		maxLevel = skill.GetSkillMaxLevel(skillIndex)

		net.SendChatPacket("/skillup " + str(skillIndex))

	## Use Skill
	def ClickSkillSlot(self, slotIndex):

		srcSlotIndex = self.__RealSkillSlotToSourceSlot(slotIndex)
		skillIndex = player.GetSkillIndex(srcSlotIndex)
		skillType = skill.GetSkillType(skillIndex)

		if not self.__CanUseSkillNow():
			if skill.SKILL_TYPE_ACTIVE == skillType:
				return

		for slotWindow in list(self.skillPageDict.values()):
			if slotWindow.HasSlot(slotIndex):
				if skill.CanUseSkill(skillIndex):
					player.ClickSkillSlot(srcSlotIndex)
					return

		mouseModule.mouseController.DeattachObject()

	## FIXME: When using a skill, find and update the slot by slot number.
	##         Very inefficient. The structure itself needs improvement.
	def OnUseSkill(self, slotIndex, coolTime):
		skillIndex = player.GetSkillIndex(slotIndex)
		skillType = skill.GetSkillType(skillIndex)

		## ACTIVE
		if skill.SKILL_TYPE_ACTIVE == skillType:
			skillGrade = player.GetSkillGrade(slotIndex)
			slotIndex = self.__GetRealSkillSlot(skillGrade, slotIndex)
		## ETC
		else:
			slotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)

		for slotWindow in list(self.skillPageDict.values()):
			if slotWindow.HasSlot(slotIndex):
				slotWindow.StoreSlotCoolTime(skillType, slotIndex, coolTime)
				self.__RestoreSlotCoolTime(slotWindow)

				return

	def OnActivateSkill(self, slotIndex):
		skillIndex = player.GetSkillIndex(slotIndex)
		skillType = skill.GetSkillType(skillIndex)
		
		## ACTIVE
		if skill.SKILL_TYPE_ACTIVE == skillType:
			skillGrade = player.GetSkillGrade(slotIndex)
			slotIndex = self.__GetRealSkillSlot(skillGrade, slotIndex)
		## ETC
		else:
			slotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)

		for slotWindow in list(self.skillPageDict.values()):
			if slotWindow.HasSlot(slotIndex):
				slotWindow.ActivateSlot(slotIndex)

				return

	def OnDeactivateSkill(self, slotIndex):
		skillIndex = player.GetSkillIndex(slotIndex)
		skillType = skill.GetSkillType(skillIndex)
		
		## ACTIVE
		if skill.SKILL_TYPE_ACTIVE == skillType:
			skillGrade = player.GetSkillGrade(slotIndex)
			slotIndex = self.__GetRealSkillSlot(skillGrade, slotIndex)
		## ETC
		else:
			slotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)

		for slotWindow in list(self.skillPageDict.values()):
			if slotWindow.HasSlot(slotIndex):
				slotWindow.DeactivateSlot(slotIndex)

				return

	def __ShowJobToolTip(self):
		self.toolTipJob.ShowToolTip()

	def SkillClearCoolTime(self, slotIndex):
		skillIndex = player.GetSkillIndex(slotIndex)
		
		if skillIndex < 1:
			return

		skillType = skill.GetSkillType(skillIndex)

		## ACTIVE
		# Map to the correct visual slot based on skill type
		if skill.SKILL_TYPE_ACTIVE == skillType:
			slotIndex = self.__GetRealSkillSlot(player.GetSkillGrade(slotIndex), slotIndex)
		else:
			slotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)

		for slotWindow in list(self.skillPageDict.values()):
			if slotWindow.HasSlot(slotIndex):
				slotWindow.SetSlotCoolTime(slotIndex, 0)

	def __HideJobToolTip(self):
		self.toolTipJob.HideToolTip()

	def __SetJobText(self, mainJob, subJob):
		if player.GetStatus(player.LEVEL)<5:
			subJob=0

	def __ShowAlignmentToolTip(self):
		self.toolTipAlignment.ShowToolTip()

	def __HideAlignmentToolTip(self):
		self.toolTipAlignment.HideToolTip()

	def __ShowStatIconToolTip(self, statKey):
		if not self.toolTip:
			return
		info = self.STAT_ICON_TOOLTIP.get(statKey)
		if not info:
			return
		title, desc = info
		self.toolTip.ClearToolTip()
		self.toolTip.SetTitle(title)
		self.toolTip.AutoAppendTextLine(desc)
		self.toolTip.AlignHorizonalCenter()
		self.toolTip.ShowToolTip()

	def __HideStatIconToolTip(self):
		if self.toolTip:
			self.toolTip.HideToolTip()

	def RefreshCharacter(self):

		if self.isLoaded==0:
			return

		## Name
		try:
			characterName = player.GetName()
			guildName = player.GetGuildName()
			self.characterNameValue.SetText(characterName)
			self.guildNameValue.SetText(guildName)
			if not guildName:
				if app.IsRTL():
					self.characterNameSlot.SetPosition(190, 34)
				else:
					self.characterNameSlot.SetPosition(109, 34)

				self.guildNameSlot.Hide()
			else:
				self.characterNameSlot.SetPosition(153, 34)
				self.guildNameSlot.Show()
		except:
			import exception
			exception.Abort("CharacterWindow.RefreshCharacter.BindObject")

		race = net.GetMainActorRace()
		group = net.GetMainActorSkillGroup()
		empire = net.GetMainActorEmpire()

		## Job Text
		job = chr.RaceToJob(race)
		self.__SetJobText(job, group)

		## FaceImage
		try:
			faceImageName = FACE_IMAGE_DICT[race]

			try:
				self.faceImage.LoadImage(faceImageName)
			except:
				print(("CharacterWindow.RefreshCharacter(race=%d, faceImageName=%s)" % (race, faceImageName)))
				self.faceImage.Hide()

		except KeyError:
			self.faceImage.Hide()

		## GroupName
		self.__SetSkillGroupName(race, group)

		self.__SetSkillSlotData(race, group, empire)

		## Skill
		if 0 == group:
			self.__SelectSkillGroup(0)
		else:
			if self.__CanUseHorseSkill():
				self.__SelectSkillGroup(0)

	def __SetSkillGroupName(self, race, group):
		job = chr.RaceToJob(race)

		if job not in self.SKILL_GROUP_NAME_DICT:
			return

		nameList = self.SKILL_GROUP_NAME_DICT[job]

		if 0 == group:
			self.skillGroupButton1.SetText(nameList[1])
			self.skillGroupButton2.SetText(nameList[2])

			if self.__CanUseHorseSkill():
				self.skillGroupButton3.SetText(localeInfo.SKILL_GROUP_HORSE)
				self.skillGroupButton3.Show()
				self.skillGroupButton3.SetPosition(95, 2)
			else:
				self.skillGroupButton3.Hide()

			self.skillGroupButton1.Show()
			self.skillGroupButton2.Show()
			self.activeSkillGroupName.Hide()
		else:
			if self.__CanUseHorseSkill():
				self.activeSkillGroupName.Hide()
				self.skillGroupButton1.SetText(nameList.get(group, "Noname"))
				self.skillGroupButton3.SetText(localeInfo.SKILL_GROUP_HORSE)
				self.skillGroupButton1.Show()
				self.skillGroupButton2.Hide()
				self.skillGroupButton3.Show()
				self.skillGroupButton3.SetPosition(50, 2)
			else:
				self.activeSkillGroupName.SetText(nameList.get(group, "Noname"))
				self.activeSkillGroupName.Show()
				self.skillGroupButton1.Hide()
				self.skillGroupButton2.Hide()
				self.skillGroupButton3.Hide()

	def __SetSkillSlotData(self, race, group, empire=0):
		## SkillIndex
		playerSettingModule.RegisterSkill(race, group, empire)

		## Event
		self.__SetSkillSlotEvent()

		## Refresh
		self.RefreshSkill()

	def __SelectSkillGroup(self, pageIndex, xxx_todo_changeme = list(range(3))):
		(PAGE_SKILL_1, PAGE_SKILL_2, PAGE_SKILL_HORSE) = xxx_todo_changeme
		for pageButton in self.skillGroupButton:
			pageButton.SetUp()

		self.skillGroupButton[pageIndex].Down()

		if pageIndex in (PAGE_SKILL_1, PAGE_SKILL_2):
			skillGroupIndex = net.GetMainActorSkillGroup()

			if bool(skillGroupIndex):
				(tmpCurSkillGroup, tmpSkillGroup) = (skillGroupIndex - 1, skillGroupIndex)
			else:
				(tmpCurSkillGroup, tmpSkillGroup) = (pageIndex, pageIndex + 1)

			self.curSelectedSkillGroup = tmpCurSkillGroup
			self.__SetSkillSlotData(net.GetMainActorRace(), tmpSkillGroup, net.GetMainActorEmpire())
		elif pageIndex == PAGE_SKILL_HORSE and self.__CanUseHorseSkill():
			self.curSelectedSkillGroup = self.PAGE_HORSE

		self.RefreshSkill()

	def __CanUseSkillNow(self):
		if 0 == net.GetMainActorSkillGroup():
			return False

		return True

	def __CanUseHorseSkill(self):
		slotIndex = player.GetSkillSlotIndex(player.SKILL_INDEX_RIDING)

		if not slotIndex:
			return False

		grade = player.GetSkillGrade(slotIndex)
		level = player.GetSkillLevel(slotIndex)

		if level < 0:
			level *= -1

		# Map to UI-displayed riding level (matches __RefreshSkillPage logic)
		# grade 1: base 1..20 shown as 20..39 (offset +19)
		# grade 2: base 1..10 shown as 30..39 (offset +29)
		# grade 3: shown as 40
		effective = 0

		if grade >= 3:
			effective = 40
		elif grade == 2:
			effective = level + 29
		elif grade == 1:
			effective = level + 19
		else:
			effective = level

		# Require displayed riding level >= 21 to enable the horse page
		return effective >= 21

	def __IsChangedHorseRidingSkillLevel(self):
		ret = False

		if -1 == self.canUseHorseSkill:
			self.canUseHorseSkill = self.__CanUseHorseSkill()

		if self.canUseHorseSkill != self.__CanUseHorseSkill():
			ret = True

		self.canUseHorseSkill = self.__CanUseHorseSkill()
		return ret

	def __GetRealSkillSlot(self, skillGrade, skillSlot):
		return skillSlot + min(skill.SKILL_GRADE_COUNT-1, skillGrade)*skill.SKILL_GRADE_STEP_COUNT

	def __GetETCSkillRealSlotIndex(self, skillSlot):
		if skillSlot > 100:
			return skillSlot
		return skillSlot % self.ACTIVE_PAGE_SLOT_COUNT

	def __RealSkillSlotToSourceSlot(self, realSkillSlot):
		if realSkillSlot > 100:
			return realSkillSlot
		if self.PAGE_HORSE == self.curSelectedSkillGroup:
			return realSkillSlot + self.ACTIVE_PAGE_SLOT_COUNT
		return realSkillSlot % skill.SKILL_GRADE_STEP_COUNT

	def __GetSkillGradeFromSlot(self, skillSlot):
		return int(skillSlot // skill.SKILL_GRADE_STEP_COUNT)

	def SelectSkillGroup(self, index):
		self.__SelectSkillGroup(index)

	def OnMouseWheelButtonUp(self):
		if "QUEST" == self.state and self.questScrollBar and self.questScrollBar.IsShow():
			self.questScrollBar.OnUp()
			return True
		return False

	def OnMouseWheelButtonDown(self):
		if "QUEST" == self.state and self.questScrollBar and self.questScrollBar.IsShow():
			self.questScrollBar.OnDown()
			return True
		return False

	def OnQuestScroll(self):
		questCount = quest.GetQuestCount()
		scrollLineCount = max(0, questCount - quest.QUEST_MAX_NUM)
		startIndex = int(scrollLineCount * self.questScrollBar.GetPos())

		if startIndex != self.questShowingStartIndex:
			self.questShowingStartIndex = startIndex
			self.RefreshQuest()

CharacterWindow._RebuildLocaleStrings()
localeInfo.RegisterReloadCallback(CharacterWindow._RebuildLocaleStrings)
