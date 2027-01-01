import app
import ui
import player
import net
import wndMgr
import messenger
import guild
import chr
import nonplayer
import localeInfo
import constInfo
import uiCommon

if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
	import item
	import skill
	import uiToolTip

	# Official 4-class skill IDs (Warrior, Ninja, Sura, Shaman) for Skill Book slide tooltip
	_BK_SKILL_IDS = (
		1, 2, 3, 4, 5, 16, 17, 18, 19, 20,
		31, 32, 33, 34, 35, 46, 47, 48, 49, 50,
		61, 62, 63, 64, 65, 66, 76, 77, 78, 79, 80, 81,
		91, 92, 93, 94, 95, 96, 106, 107, 108, 109, 110, 111,
	)

	def _IS_SET(flag, bit):
		return (flag & bit) != 0

	def _L(name, default):
		return getattr(localeInfo, name, default)

	# Standard Metin2 race flag / resist / enchant indices (matches m2dev TMobTable)
	_RACE_FLAG_DICT = (
		(1 << 0, "TARGET_INFO_RACE_ANIMAL", "Animal"),
		(1 << 1, "TARGET_INFO_RACE_UNDEAD", "Undead"),
		(1 << 2, "TARGET_INFO_RACE_DEVIL", "Devil"),
		(1 << 3, "TARGET_INFO_RACE_HUMAN", "Half Human"),
		(1 << 4, "TARGET_INFO_RACE_ORC", "Orc"),
		(1 << 5, "TARGET_INFO_RACE_MILGYO", "Mystic"),
		(1 << 6, "TARGET_INFO_RACE_INSECT", "Insect"),
		(1 << 9, "TARGET_INFO_RACE_DESERT", "Desert"),
		(1 << 10, "TARGET_INFO_RACE_TREE", "Tree"),
	)

	_MOB_ENCHANT_SLOW = 1
	_MOB_ENCHANT_POISON = 2
	_MOB_ENCHANT_STUN = 3
	_MOB_ENCHANT_CRITICAL = 4
	_MOB_ENCHANT_PENETRATE = 5

	_MOB_RESIST_SWORD = 0
	_MOB_RESIST_TWOHAND = 1
	_MOB_RESIST_DAGGER = 2
	_MOB_RESIST_BELL = 3
	_MOB_RESIST_FAN = 4
	_MOB_RESIST_BOW = 5
	_MOB_RESIST_FIRE = 6
	_MOB_RESIST_ELECT = 7
	_MOB_RESIST_MAGIC = 8
	_MOB_RESIST_WIND = 9
	_MOB_RESIST_POISON = 10

	class MobItemDropWindow(ui.BoardWithTitleBar):
		BOARD_WIDTH = 200
		BOARD_HEIGHT = 355

		def __init__(self):
			ui.BoardWithTitleBar.__init__(self)
			self.race_vnum = 0
			self.page_count = 0
			self.page = 0
			self.drop_dict = {}
			self.slide_time = 0.0
			self.slide_idx = 0
			self.hover_slot = -1
			self.tooltip_item = uiToolTip.ItemToolTip()
			self.__LoadWindow()

		def __del__(self):
			ui.BoardWithTitleBar.__del__(self)

		def __LoadWindow(self):
			self.SetWindowName("MobItemDropWindow")
			self.AddFlag("movable")
			self.AddFlag("float")

			self.SetSize(self.BOARD_WIDTH, self.BOARD_HEIGHT)
			self.SetCenterPosition()
			self.SetCloseEvent(ui.__mem_func__(self.Close))
			self.SetTitleName(_L("TARGET_INFO_ITEM_DROP", "Item Drops"))

			panel = ui.ThinBoard()
			panel.SetParent(self)
			panel.SetPosition(10, 32)
			panel.SetSize(self.BOARD_WIDTH - 20, self.BOARD_HEIGHT - 44)
			panel.Show()
			self.panel = panel

			slot_window = ui.GridSlotWindow()
			slot_window.SetParent(self.panel)
			slot_window.SetWindowHorizontalAlignCenter()
			slot_window.SetPosition(0, 10)
			slot_window.ArrangeSlot(
				0,
				nonplayer.MAX_MOB_ITEM_DROP_GRID_SLOT_X,
				nonplayer.MAX_MOB_ITEM_DROP_GRID_SLOT_Y,
				32, 32, 0, 0
			)
			slot_window.SetSlotBaseImage("d:/ymir work/ui/public/Slot_Base.sub", 1.0, 1.0, 1.0, 1.0)
			slot_window.RefreshSlot()
			slot_window.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInSlot))
			slot_window.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutSlot))
			slot_window.Show()
			self.slot_window = slot_window

			prev_button = ui.Button()
			prev_button.SetParent(self.panel)
			prev_button.SetPosition(-40, 28)
			prev_button.SetWindowHorizontalAlignCenter()
			prev_button.SetWindowVerticalAlignBottom()
			prev_button.SetUpVisual("d:/ymir work/ui/public/public_intro_btn/prev_btn_01.sub")
			prev_button.SetOverVisual("d:/ymir work/ui/public/public_intro_btn/prev_btn_02.sub")
			prev_button.SetDownVisual("d:/ymir work/ui/public/public_intro_btn/prev_btn_01.sub")
			prev_button.SetEvent(ui.__mem_func__(self.__SetPage), -1)
			prev_button.Show()
			self.prev_button = prev_button

			next_button = ui.Button()
			next_button.SetParent(self.panel)
			next_button.SetPosition(40, 28)
			next_button.SetWindowHorizontalAlignCenter()
			next_button.SetWindowVerticalAlignBottom()
			next_button.SetUpVisual("d:/ymir work/ui/public/public_intro_btn/next_btn_01.sub")
			next_button.SetOverVisual("d:/ymir work/ui/public/public_intro_btn/next_btn_02.sub")
			next_button.SetDownVisual("d:/ymir work/ui/public/public_intro_btn/next_btn_01.sub")
			next_button.SetEvent(ui.__mem_func__(self.__SetPage), 1)
			next_button.Show()
			self.next_button = next_button

			page_bar = ui.Bar()
			page_bar.SetParent(self.panel)
			page_bar.SetSize(32, 18)
			page_bar.SetPosition(0, 29)
			page_bar.SetWindowHorizontalAlignCenter()
			page_bar.SetWindowVerticalAlignBottom()
			page_bar.SetColor(0x99000000)
			page_bar.Show()
			self.page_bar = page_bar

			page_text = ui.TextLine()
			page_text.SetParent(self.page_bar)
			page_text.SetPosition(0, 2)
			page_text.SetWindowHorizontalAlignCenter()
			page_text.SetHorizontalAlignCenter()
			page_text.SetText("1 / 1")
			page_text.Show()
			self.page_text = page_text

		def __GetGroupKey(self, vnum):
			item.SelectItem(vnum)
			itype = item.GetItemType()
			if itype == item.ITEM_TYPE_METIN:
				stone_id = vnum % 100
				# Only official 14 stones (30..43); skip Lycan/non-official (0,4,8,12)
				if stone_id < 30 or stone_id > 43:
					return None
				# Share one rotating slot across all available stones and grades.
				return ("metin", 0)
			if itype == item.ITEM_TYPE_SKILLBOOK:
				return ("book", 0)
			if itype in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
				# Group +0..+9 variants sharing base vnum
				base = (vnum // 10) * 10
				return ("equip", base)
			return ("single", vnum)

		def __BuildGroupedDropDict(self, raw_drop_list):
			# raw_drop_list: list of (page, pos, vnum, count)
			groups = {}
			order = []
			for _, _, vnum, count in raw_drop_list:
				key = self.__GetGroupKey(vnum)
				if key is None:
					continue
				if key not in groups:
					groups[key] = []
					order.append(key)
				if not any(v == vnum for v, _ in groups[key]):
					groups[key].append((vnum, count))

			if self.race_vnum in (6091, 6191):
				rewards = (89019 if self.race_vnum == 6091 else 54703, 50513, 70102, 89014, 100500, 900010, 89017, 25041)
				order.sort(key=lambda key: rewards.index(key[1]) if key[1] in rewards else len(rewards))

			if self.race_vnum == 2598 or 8001 <= self.race_vnum <= 8114:
				priority = (50186, 50513, 25040, 25041, 89014, 900012, 100500, 70102, 71158)
				if self.race_vnum != 2598:
					priority = (50300, 50513, 71094, 71001, 100300, 25040, 71026)

				def reward_order(key):
					vnum = groups[key][0][0]
					if vnum in priority:
						return (0, priority.index(vnum))
					if key[0] in ("book", "metin"):
						return (1, vnum)
					if vnum == 71227:
						return (3, 0)
					item.SelectItem(vnum)
					kind = item.GetItemType()
					if kind == item.ITEM_TYPE_COSTUME:
						return (3, vnum)
					if kind == item.ITEM_TYPE_ARMOR:
						return (4, vnum)
					if kind == item.ITEM_TYPE_WEAPON:
						return (5, vnum)
					return (2, vnum)

				order.sort(key=reward_order)

			# Sort equip variants by vnum (+0 -> +9)
			for key in order:
				if key[0] == "metin":
					groups[key].sort(key=lambda x: (x[0] % 100, -x[0]))
				elif key[0] == "equip":
					groups[key].sort(key=lambda x: x[0])

			# Pack grouped entries cleanly into 5x8 grid pages
			W = nonplayer.MAX_MOB_ITEM_DROP_GRID_SLOT_X
			H = nonplayer.MAX_MOB_ITEM_DROP_GRID_SLOT_Y
			def make_grid():
				return [0] * (W * H)
			def find_blank(grid, h):
				if h <= 0 or h > H:
					return -1
				for y in range(H - h + 1):
					for x in range(W):
						if all(grid[(y + k) * W + x] == 0 for k in range(h)):
							return y * W + x
				return -1
			def put(grid, pos, h):
				x = pos % W
				y = pos // W
				for k in range(h):
					if y + k < H:
						grid[(y + k) * W + x] = 1

			result = {0: {}}
			grid = make_grid()
			page = 0

			for key in order:
				variants = groups[key]
				# Use max height across variants so sliding never overlaps neighbors
				max_h = 1
				for v, _ in variants:
					item.SelectItem(v)
					_, h = item.GetItemSize()
					if h > max_h:
						max_h = h
				pos = find_blank(grid, max_h)
				if pos < 0:
					page += 1
					result[page] = {}
					grid = make_grid()
					pos = find_blank(grid, max_h)
				if pos >= 0:
					put(grid, pos, max_h)
					result[page][pos] = (key[0], variants)

			return page, result

		def __ShowSlotToolTip(self, slot_num):
			if not self.tooltip_item or self.page not in self.drop_dict:
				return
			if slot_num not in self.drop_dict[self.page]:
				return
			gtype, variants = self.drop_dict[self.page][slot_num]
			cur_vnum, cur_count = variants[self.slide_idx % len(variants)]
			if gtype == "book" or cur_vnum == 50300:
				item.SelectItem(cur_vnum)
				sk_id = _BK_SKILL_IDS[self.slide_idx % len(_BK_SKILL_IDS)]
				try:
					sk_name = skill.GetSkillName(sk_id)
				except Exception:
					sk_name = ""
				base_name = item.GetItemName()
				self.tooltip_item.ClearToolTip()
				self.tooltip_item.SetTitle((sk_name + " " + base_name) if sk_name else base_name)
				desc = item.GetItemDescription()
				if desc:
					self.tooltip_item.AppendDescription(desc)
				summary = item.GetItemSummary()
				if summary:
					self.tooltip_item.AppendDescription(summary, self.tooltip_item.CONDITION_COLOR)
				self.tooltip_item.ShowToolTip()
			else:
				self.tooltip_item.SetItemToolTip(cur_vnum)
			self.tooltip_item.SetTop()
			self.tooltip_item.Show()

		def __OnOverInSlot(self, slot_num):
			self.hover_slot = slot_num
			self.__ShowSlotToolTip(slot_num)

		def __OnOverOutSlot(self):
			self.hover_slot = -1
			if self.tooltip_item:
				self.tooltip_item.HideToolTip()

		def __RefreshItems(self):
			for i in range(nonplayer.MAX_MOB_ITEM_DROP_GRID_SIZE):
				self.slot_window.ClearSlot(i)

			if self.page in self.drop_dict:
				for pos, (gtype, variants) in self.drop_dict[self.page].items():
					vnum, count = variants[self.slide_idx % len(variants)]
					self.slot_window.SetItemSlot(pos, vnum, count)

			self.slot_window.RefreshSlot()

		def __SetPage(self, delta):
			next_page = self.page + delta
			if 0 <= next_page <= self.page_count:
				self.page = next_page
				self.page_text.SetText("%d/%d" % (self.page + 1, self.page_count + 1))
				self.__RefreshItems()

		def Refresh(self):
			self.page = 0
			self.slide_idx = 0
			self.slide_time = app.GetTime()
			_, raw_drop_list = nonplayer.GetMonsterItemDrop(self.race_vnum)
			self.page_count, self.drop_dict = self.__BuildGroupedDropDict(raw_drop_list)
			for control in (self.prev_button, self.next_button, self.page_bar, self.page_text):
				if self.page_count:
					control.Show()
				else:
					control.Hide()
			self.__SetPage(0)

		def OnUpdate(self):
			if not self.IsShow():
				return
			now = app.GetTime()
			if now - self.slide_time >= 1.2:
				self.slide_time = now
				self.slide_idx += 1
				self.__RefreshItems()
				if self.hover_slot >= 0:
					self.__ShowSlotToolTip(self.hover_slot)

		def Open(self, race_vnum, anchor_wnd=None):
			self.race_vnum = race_vnum
			name = nonplayer.GetMonsterName(self.race_vnum)
			self.SetTitleName(name if name else _L("TARGET_INFO_ITEM_DROP", "Item Drops"))
			if anchor_wnd is not None:
				parent_wnd = getattr(anchor_wnd, "parent", None)
				if parent_wnd is not None:
					tx, ty = parent_wnd.GetGlobalPosition()
					px = max(tx + parent_wnd.GetWidth() + 8, anchor_wnd.GetGlobalPosition()[0] + anchor_wnd.GetWidth() + 10)
					py = ty + parent_wnd.GetHeight() + 4
				else:
					ax, ay = anchor_wnd.GetGlobalPosition()
					px = ax + anchor_wnd.GetWidth() + 10
					py = ay + 16
				sw = wndMgr.GetScreenWidth()
				sh = wndMgr.GetScreenHeight()
				if px + self.BOARD_WIDTH > sw:
					px = max(0, anchor_wnd.GetGlobalPosition()[0] - self.BOARD_WIDTH - 10)
				if py + self.BOARD_HEIGHT > sh:
					py = max(0, sh - self.BOARD_HEIGHT - 10)
				self.SetPosition(px, py)
			else:
				self.SetCenterPosition()
			self.SetTop()
			self.Show()
			self.Refresh()

		def Close(self):
			self.__OnOverOutSlot()
			self.Hide()

		def OnPressEscapeKey(self):
			self.Close()
			return True

	class TargetDetailsThinBoard(ui.ThinBoard):
		BOARD_WIDTH = 280
		PERCENT_BY_DELTA_LEVEL = (
			1, 5, 10, 20, 30, 50, 70, 80, 85, 90,
			92, 94, 96, 98, 100, 100, 105, 110, 115, 120,
			125, 130, 135, 140, 145, 150, 155, 160, 165, 170,
			180
		)
		THINBOARD_BAR_GAP = 3
		THINBOARD_BAR_COLOR = 0x66111111
		THINBOARD_BAR_TEXT_COLOR = 0xffFFFFE0

		def __init__(self, parent):
			ui.ThinBoard.__init__(self)
			self.SetSize(self.BOARD_WIDTH, 0)

			self.parent = parent
			self.race_vnum = 0
			self.attr_page = 0
			self.attr_page_dict = {}
			self.attr_show_null_value = False
			self.attr_show_color = True
			self.help_tooltip_height_dict = {}
			self.children_list = []
			self.height = 0
			self.item_drop_window = MobItemDropWindow()

			self.SetWindowName("TargetDetailsThinBoard")
			self.SetPosition(0, 52)
			self.SetWindowHorizontalAlignCenter()

		def __del__(self):
			ui.ThinBoard.__del__(self)

		def __AppendHeight(self, h):
			self.height += h
			self.SetSize(self.BOARD_WIDTH, self.height)

		def __AppendChild(self, child, h):
			self.children_list.append(child)
			self.__AppendHeight(h)

		def __AppendSeperator(self, space=22):
			image = ui.ImageBox()
			image.SetParent(self)
			image.AddFlag("not_pick")
			image.LoadImage("d:/ymir work/ui/pattern/seperator.tga")
			image.SetPosition(0, self.height + image.GetTop() - 10)
			image.SetWindowHorizontalAlignCenter()
			image.Show()
			self.__AppendChild(image, space)

		def __AppendHorizontalLine(self, line_size=0):
			if line_size == 0:
				line_size = self.BOARD_WIDTH - 50
			for i in range(2):
				line = ui.Line()
				line.SetParent(self)
				line.SetSize(line_size, 0)
				line.SetColor(0x66c7c7c7 if i == 0 else 0xff000000)
				line.SetPosition((self.BOARD_WIDTH // 2) - (line_size // 2), self.height + 2 + i)
				line.Show()
				self.__AppendChild(line, 0)
			self.__AppendHeight(7)

		def __AutoAppendTextLine(self, text, font_color=0):
			text_line = ui.TextLine()
			text_line.SetParent(self)
			text_line.SetPosition(0, self.height)
			text_line.SetWindowHorizontalAlignCenter()
			text_line.SetHorizontalAlignCenter()
			text_line.SetText(text)
			if font_color != 0:
				text_line.SetPackedFontColor(font_color)
			text_line.SetOutline(True)
			text_line.Show()
			self.__AppendChild(text_line, 16)
			return text_line

		def __AutoAppendTitleLine(self, text):
			self.__AutoAppendTextLine(text, 0xfffff2cc)

		def __AutoAppendTextValueLine(self, fmt, value):
			if value == 0 and not self.attr_show_null_value:
				return
			if self.attr_show_color:
				color = 0xFFFF6F61 if value > 0 else (0xFF98FB98 if value < 0 else 0)
			else:
				color = 0
			self.__AutoAppendTextLine(fmt % value, color)

		def __AppendCheckToggle(self, text, checked, on_toggle):
			lbl = ui.TextLine()
			lbl.SetParent(self)
			lbl.SetText(text)
			lbl_w, _ = lbl.GetTextSize()
			total_w = 14 + 6 + lbl_w
			start_x = max(8, (self.GetWidth() - total_w) // 2)

			border = ui.Bar()
			border.SetParent(self)
			border.SetSize(14, 14)
			border.SetPosition(start_x, self.height + 1)
			border.SetColor(0xFFBBA972 if checked else 0xFF777777)
			border.Show()

			inner = ui.Bar()
			inner.SetParent(border)
			inner.SetSize(12, 12)
			inner.SetPosition(1, 1)
			inner.SetColor(0xFF2B2418 if checked else 0xFF141414)
			inner.Show()

			mark = ui.TextLine()
			mark.SetParent(inner)
			mark.SetPosition(0, -1)
			mark.SetWindowHorizontalAlignCenter()
			mark.SetHorizontalAlignCenter()
			mark.SetText("X" if checked else "")
			mark.SetPackedFontColor(0xFFFFD966)
			mark.SetOutline(True)
			mark.Show()

			hit = ui.Button()
			hit.SetParent(border)
			hit.SetSize(14, 14)
			hit.SetPosition(0, 0)
			hit.SetEvent(ui.__mem_func__(on_toggle))
			hit.Show()

			lbl.SetPosition(start_x + 20, self.height + 1)
			lbl.SetPackedFontColor(0xfffffff1)
			lbl.SetOutline(True)
			lbl.Show()

			self.__AppendChild(border, 0)
			self.__AppendChild(inner, 0)
			self.__AppendChild(mark, 0)
			self.__AppendChild(hit, 0)
			self.__AppendChild(lbl, 18)

		def __AppendQuestionBtn(self, tooltip_lines, y_pos):
			btn = ui.Button()
			btn.SetParent(self)
			btn.SetUpVisual("d:/ymir work/ui/pattern/q_mark_01.tga")
			btn.SetOverVisual("d:/ymir work/ui/pattern/q_mark_02.tga")
			btn.SetDownVisual("d:/ymir work/ui/pattern/q_mark_01.tga")
			btn.SetPosition(18, y_pos - 12)
			tt = uiToolTip.ToolTip()
			tt.ClearToolTip()
			for line in tooltip_lines:
				tt.AutoAppendTextLine(line, self.THINBOARD_BAR_TEXT_COLOR)
			tt.AlignHorizonalCenter()
			btn.SetToolTipWindow(tt)
			btn.Show()
			self.__AppendChild(btn, 0)
			self.__AppendChild(tt, 0)

		def __ToggleShowAttrNull(self):
			self.attr_show_null_value = not self.attr_show_null_value
			self.Refresh()

		def __ToggleShowAttrColor(self):
			self.attr_show_color = not self.attr_show_color
			self.Refresh()

		def __AppendArrows(self, prev_func, next_func):
			prev_btn = ui.Button()
			prev_btn.SetParent(self)
			prev_btn.SetPosition(25, self.height + 4)
			prev_btn.SetUpVisual("d:/ymir work/ui/public/public_intro_btn/prev_btn_01.sub")
			prev_btn.SetOverVisual("d:/ymir work/ui/public/public_intro_btn/prev_btn_02.sub")
			prev_btn.SetDownVisual("d:/ymir work/ui/public/public_intro_btn/prev_btn_01.sub")
			prev_btn.SetEvent(ui.__mem_func__(prev_func))
			prev_btn.Show()

			next_btn = ui.Button()
			next_btn.SetParent(self)
			next_btn.SetPosition(self.BOARD_WIDTH - 45, self.height + 4)
			next_btn.SetUpVisual("d:/ymir work/ui/public/public_intro_btn/next_btn_01.sub")
			next_btn.SetOverVisual("d:/ymir work/ui/public/public_intro_btn/next_btn_02.sub")
			next_btn.SetDownVisual("d:/ymir work/ui/public/public_intro_btn/next_btn_01.sub")
			next_btn.SetEvent(ui.__mem_func__(next_func))
			next_btn.Show()

			self.__AppendChild(prev_btn, 0)
			self.__AppendChild(next_btn, 0)
			self.__AppendHeight(4)

		def __MakeSimpleTooltip(self, text):
			tt = uiToolTip.ToolTip()
			tt.ClearToolTip()
			tt.AutoAppendTextLine(text, self.THINBOARD_BAR_TEXT_COLOR)
			tt.AlignHorizonalCenter()
			return tt

		def __CalculateValueLvDelta(self, player_level, victim_level, exp):
			idx = min(max(0, (victim_level + 15) - player_level), len(self.PERCENT_BY_DELTA_LEVEL) - 1)
			return (exp * self.PERCENT_BY_DELTA_LEVEL[idx]) // 100

		def __AppendDefaultDetails(self):
			race_flag = nonplayer.GetRaceFlag()
			race_names = [_L(k, d) for bit, k, d in _RACE_FLAG_DICT if _IS_SET(race_flag, bit)]
			if race_names:
				self.__AutoAppendTextLine(_L("TARGET_INFO_RACE", "Race : %s") % ", ".join(race_names))
			elif nonplayer.IsStone():
				self.__AutoAppendTextLine(_L("TARGET_INFO_RACE", "Race : %s") % _L("TARGET_INFO_RACE_METIN", "Metin Stone"))
			else:
				self.__AutoAppendTextLine(_L("TARGET_INFO_RACE", "Race : %s") % _L("TARGET_INFO_RACE_UNKNOWN", "Unknown"))

			max_hp = nonplayer.GetMaxHP()
			regen_pct = nonplayer.GetRegenPercent()
			regen_cycle = nonplayer.GetRegenCycle()
			regen_hp = max(1, (max_hp * regen_pct) // 100)

			self.__AutoAppendTextLine(_L("TARGET_INFO_MAX_HP", "Max. HP : %s") % localeInfo.NumberToDecimal(max_hp))
			self.__AutoAppendTextLine(_L("TARGET_INFO_HP_REGEN", "HP Regen : %d%% (%s) / %d sec.") % (regen_pct, localeInfo.NumberToDecimal(regen_hp), regen_cycle))
			self.__AppendHeight(4)

		def __AppendAttrDetails(self):
			if nonplayer.IsStone():
				return

			attr_dict = {
				0: [
					(_L("TARGET_INFO_RESIST_SWORD", "Sword Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_SWORD)),
					(_L("TARGET_INFO_RESIST_TWOHAND", "Two-Hand Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_TWOHAND)),
					(_L("TARGET_INFO_RESIST_DAGGER", "Dagger Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_DAGGER)),
					(_L("TARGET_INFO_RESIST_BOW", "Bow Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_BOW)),
					(_L("TARGET_INFO_RESIST_BELL", "Bell Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_BELL)),
					(_L("TARGET_INFO_RESIST_FAN", "Fan Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_FAN)),
				],
				1: [
					(_L("TARGET_INFO_RESIST_FIRE", "Fire Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_FIRE)),
					(_L("TARGET_INFO_RESIST_ELECT", "Lightning Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_ELECT)),
					(_L("TARGET_INFO_RESIST_MAGIC", "Magic Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_MAGIC)),
					(_L("TARGET_INFO_RESIST_WIND", "Wind Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_WIND)),
					(_L("TARGET_INFO_RESIST_POISON", "Poison Resist : %d%%"), nonplayer.GetResist(_MOB_RESIST_POISON)),
				],
				2: [
					(_L("TARGET_INFO_ENCHANT_SLOW", "Slow chance %d%%"), nonplayer.GetEnchant(_MOB_ENCHANT_SLOW)),
					(_L("TARGET_INFO_ENCHANT_STUN", "Stun chance %d%%"), nonplayer.GetEnchant(_MOB_ENCHANT_STUN)),
					(_L("TARGET_INFO_ENCHANT_POISON", "Poison chance %d%%"), nonplayer.GetEnchant(_MOB_ENCHANT_POISON)),
					(_L("TARGET_INFO_ENCHANT_CRITICAL", "Critical chance +%d%%"), nonplayer.GetEnchant(_MOB_ENCHANT_CRITICAL)),
					(_L("TARGET_INFO_ENCHANT_PENETRATE", "Piercing chance %d%%"), nonplayer.GetEnchant(_MOB_ENCHANT_PENETRATE)),
				],
			}

			titles = {
				0: _L("TARGET_INFO_RESIST_WEAPON_TITLE", "Weapon Resistances"),
				1: _L("TARGET_INFO_RESIST_ELEMENT_TITLE", "Element Resistances"),
				2: _L("TARGET_INFO_ENCHANT_TITLE", "Enchantments"),
			}

			self.attr_page_dict = {}
			idx = 0
			for k, items in attr_dict.items():
				if any(val != 0 for _, val in items):
					self.attr_page_dict[idx] = k
					idx += 1

			if idx == 0:
				return

			if self.attr_page >= idx:
				self.attr_page = 0

			self.__AppendHorizontalLine()
			self.help_tooltip_height_dict["attr"] = self.height
			self.__AppendCheckToggle(_L("TARGET_INFO_CHECKBOX_SHOW_ATTR_NULL_VALUE", "Show zero values"), self.attr_show_null_value, self.__ToggleShowAttrNull)
			self.__AppendCheckToggle(_L("TARGET_INFO_CHECKBOX_SHOW_ATTR_COLOR", "Show colored values"), self.attr_show_color, self.__ToggleShowAttrColor)
			self.__AppendSeperator(16)
			if idx > 1:
				self.__AppendArrows(self.__OnClickPrevResistDetails, self.__OnClickNextResistDetails)

			page_key = self.attr_page_dict[self.attr_page]
			self.__AutoAppendTitleLine(titles[page_key])
			for fmt, val in attr_dict[page_key]:
				self.__AutoAppendTextValueLine(fmt, val)

		def __AppendRewardDetails(self):
			self.__AppendHorizontalLine()
			self.help_tooltip_height_dict["reward"] = self.height
			my_level = player.GetStatus(player.LEVEL)
			level = nonplayer.GetLevel()

			exp_val = self.__CalculateValueLvDelta(my_level, level, nonplayer.GetExp())
			self.__AutoAppendTextLine(_L("TARGET_INFO_EXP", "Experience : %s") % localeInfo.NumberToDecimal(exp_val))
			self.__AutoAppendTextLine(_L("TARGET_INFO_GOLD_MIN_MAX", "Yang : %s - %s") % (localeInfo.NumberToDecimal(nonplayer.GetMinGold()), localeInfo.NumberToDecimal(nonplayer.GetMaxGold())))
			self.__AppendHeight(4)

			if nonplayer.GetDropMetinStone():
				self.__AutoAppendTextLine(_L("TARGET_INFO_METIN_STONE_DROP", "Possible drop of a Metin Stone."))
				self.__AppendHeight(4)

			button = ui.Button()
			button.SetParent(self)
			button.SetDisableVisual("d:/ymir work/ui/game/treasure_hunt/event/reward_list/reward_off_btn_default.sub")
			button.SetUpVisual("d:/ymir work/ui/game/treasure_hunt/event/reward_list/reward_on_btn_default.sub")
			button.SetOverVisual("d:/ymir work/ui/game/treasure_hunt/event/reward_list/reward_on_btn_over.sub")
			button.SetDownVisual("d:/ymir work/ui/game/treasure_hunt/event/reward_list/reward_on_btn_down.sub")
			button.SetPosition(0, self.height)
			button.SetWindowHorizontalAlignCenter()
			button.SetEvent(ui.__mem_func__(self.__OnClickMobItemDropButton))

			if nonplayer.HasMonsterItemDrop(self.race_vnum):
				button.SetToolTipWindow(self.__MakeSimpleTooltip(_L("TARGET_INFO_ITEM_DROP", "Item Drops")))
				button.Enable()
			else:
				button.Disable()
				button.SetToolTipWindow(self.__MakeSimpleTooltip(_L("TARGET_INFO_NO_ITEM_DROP", "No item drops.")))

			button.Show()
			self.__AppendChild(button, button.GetHeight() + 5)

		def __OnClickMobItemDropButton(self):
			if self.item_drop_window:
				self.item_drop_window.Open(self.race_vnum, self)

		def __OnClickPrevResistDetails(self):
			if not self.attr_page_dict:
				return
			self.attr_page = (self.attr_page - 1) % len(self.attr_page_dict)
			self.Refresh()

		def __OnClickNextResistDetails(self):
			if not self.attr_page_dict:
				return
			self.attr_page = (self.attr_page + 1) % len(self.attr_page_dict)
			self.Refresh()

		def Refresh(self):
			self.children_list = []
			self.help_tooltip_height_dict = {}
			self.height = 0
			self.__AppendSeperator()
			if self.race_vnum != 0:
				nonplayer.SelectMob(self.race_vnum)
				self.__AppendDefaultDetails()
				self.__AppendAttrDetails()
				self.__AppendRewardDetails()
				self.__AppendSeperator(14)
				if "attr" in self.help_tooltip_height_dict:
					self.__AppendQuestionBtn([
						_L("TARGET_INFO_ATTR_TOOLTIP_TITLE", "Attributes"),
						_L("TARGET_INFO_ATTR_TOOLTIP_LIST1", "Monster resistances and"),
						_L("TARGET_INFO_ATTR_TOOLTIP_LIST2", "enchantments."),
					], self.help_tooltip_height_dict["attr"])
				if "reward" in self.help_tooltip_height_dict:
					self.__AppendQuestionBtn([
						_L("TARGET_INFO_REWARD_TOOLTIP_TITLE", "Rewards"),
						_L("TARGET_INFO_REWARD_TOOLTIP_LIST1", "Experience scales with"),
						_L("TARGET_INFO_REWARD_TOOLTIP_LIST2", "your character level."),
					], self.help_tooltip_height_dict["reward"])

		def Open(self, race_vnum):
			self.race_vnum = race_vnum
			self.attr_page = 0
			self.SetTop()
			self.Show()
			self.Refresh()

		def Close(self):
			if self.item_drop_window:
				self.item_drop_window.Close()
			self.Hide()

		def Destroy(self):
			if self.item_drop_window:
				self.item_drop_window.Close()
				self.item_drop_window = None
			self.children_list = []

		def OnPressEscapeKey(self):
			self.Close()
			return True

if getattr(app, "ENABLE_ELEMENTAL_TARGET", 0):
	ELEMENTAL_PATH = "d:/ymir work/ui/game/12zi/element/{}.sub"

	SUB_RACE_FLAG_TO_FILENAME = {
		nonplayer.RACE_FLAG_ATT_ELEC:	ELEMENTAL_PATH.format("elect"),
		nonplayer.RACE_FLAG_ATT_FIRE:	ELEMENTAL_PATH.format("fire"),
		nonplayer.RACE_FLAG_ATT_ICE:	ELEMENTAL_PATH.format("ice"),
		nonplayer.RACE_FLAG_ATT_WIND:	ELEMENTAL_PATH.format("wind"),
		nonplayer.RACE_FLAG_ATT_EARTH:	ELEMENTAL_PATH.format("earth"),
		nonplayer.RACE_FLAG_ATT_DARK:	ELEMENTAL_PATH.format("dark"),
	}

	def _HAS_ELEMENT_FLAG(value, flag):
		return (value & flag) == flag

	def GetElementalFilename(mobVnum):
		if not mobVnum or mobVnum < 0:
			return ""

		dwRaceFlag = nonplayer.GetMonsterRaceFlag(mobVnum)
		for k, v in SUB_RACE_FLAG_TO_FILENAME.items():
			if _HAS_ELEMENT_FLAG(dwRaceFlag, k):
				return v
		return ""

class TargetBoard(ui.ThinBoard):

	# Locale-independent button identifiers (never use translated strings as dict keys)
	BTN_WHISPER = 0
	BTN_EXCHANGE = 1
	BTN_FIGHT = 2
	BTN_ACCEPT_FIGHT = 3
	BTN_AVENGE = 4
	BTN_FRIEND = 5
	BTN_INVITE_PARTY = 6
	BTN_LEAVE_PARTY = 7
	BTN_EXCLUDE = 8
	BTN_INVITE_GUILD = 9
	BTN_REMOVE_GUILD = 10
	BTN_DISMOUNT = 11
	BTN_EXIT_OBSERVER = 12
	BTN_VIEW_EQUIPMENT = 13
	BTN_REQUEST_ENTER_PARTY = 14
	BTN_BUILDING_DESTROY = 15
	BTN_EMOTION_ALLOW = 16
	BTN_VOTE_BLOCK_CHAT = 17

	# (buttonId, localeInfo attribute name) — text resolved at __init__ time
	BUTTON_CONFIG = (
		(BTN_WHISPER, "TARGET_BUTTON_WHISPER"),
		(BTN_EXCHANGE, "TARGET_BUTTON_EXCHANGE"),
		(BTN_FIGHT, "TARGET_BUTTON_FIGHT"),
		(BTN_ACCEPT_FIGHT, "TARGET_BUTTON_ACCEPT_FIGHT"),
		(BTN_AVENGE, "TARGET_BUTTON_AVENGE"),
		(BTN_FRIEND, "TARGET_BUTTON_FRIEND"),
		(BTN_INVITE_PARTY, "TARGET_BUTTON_INVITE_PARTY"),
		(BTN_LEAVE_PARTY, "TARGET_BUTTON_LEAVE_PARTY"),
		(BTN_EXCLUDE, "TARGET_BUTTON_EXCLUDE"),
		(BTN_INVITE_GUILD, "TARGET_BUTTON_INVITE_GUILD"),
		(BTN_REMOVE_GUILD, "TARGET_BUTTON_REMOVE_GUILD"),
		(BTN_DISMOUNT, "TARGET_BUTTON_DISMOUNT"),
		(BTN_EXIT_OBSERVER, "TARGET_BUTTON_EXIT_OBSERVER"),
		(BTN_VIEW_EQUIPMENT, "TARGET_BUTTON_VIEW_EQUIPMENT"),
		(BTN_REQUEST_ENTER_PARTY, "TARGET_BUTTON_REQUEST_ENTER_PARTY"),
		(BTN_BUILDING_DESTROY, "TARGET_BUTTON_BUILDING_DESTROY"),
		(BTN_EMOTION_ALLOW, "TARGET_BUTTON_EMOTION_ALLOW"),
		(BTN_VOTE_BLOCK_CHAT, "VOTE_BLOCK_CHAT"),
	)

	GRADE_NAME = {}
	EXCHANGE_LIMIT_RANGE = 3000

	@staticmethod
	def _RebuildLocaleStrings():
		TargetBoard.GRADE_NAME = {
			nonplayer.PAWN : localeInfo.TARGET_LEVEL_PAWN,
			nonplayer.S_PAWN : localeInfo.TARGET_LEVEL_S_PAWN,
			nonplayer.KNIGHT : localeInfo.TARGET_LEVEL_KNIGHT,
			nonplayer.S_KNIGHT : localeInfo.TARGET_LEVEL_S_KNIGHT,
			nonplayer.BOSS : localeInfo.TARGET_LEVEL_BOSS,
			nonplayer.KING : localeInfo.TARGET_LEVEL_KING,
		}

	def __init__(self):
		ui.ThinBoard.__init__(self)

		name = ui.TextLine()
		name.SetParent(self)
		name.SetDefaultFontName()
		name.SetOutline()
		name.Show()

		hpGauge = ui.Gauge()
		hpGauge.SetParent(self)
		hpGauge.MakeGauge(130, "red")
		hpGauge.Hide()

		if getattr(app, "ENABLE_ELEMENTAL_TARGET", 0):
			elementImage = ui.ImageBox()
			elementImage.SetParent(self)
			elementImage.Hide()
			self.elementImage = elementImage

		closeButton = ui.Button()
		closeButton.SetParent(self)
		closeButton.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
		closeButton.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
		closeButton.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
		closeButton.SetPosition(30, 13)

		if app.IsRTL():
			hpGauge.SetPosition(55, 17)
			hpGauge.SetWindowHorizontalAlignLeft()
			closeButton.SetWindowHorizontalAlignLeft()
		else:
			hpGauge.SetPosition(175, 17)
			hpGauge.SetWindowHorizontalAlignRight()
			closeButton.SetWindowHorizontalAlignRight()

		closeButton.SetEvent(ui.__mem_func__(self.OnPressedCloseButton))
		closeButton.Show()

		if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
			target_details_button = ui.Button()
			target_details_button.SetParent(self)
			target_details_button.SetUpVisual("d:/ymir work/ui/pattern/q_mark_01.tga")
			target_details_button.SetOverVisual("d:/ymir work/ui/pattern/q_mark_02.tga")
			target_details_button.SetDownVisual("d:/ymir work/ui/pattern/q_mark_01.tga")
			target_details_button.SetEvent(ui.__mem_func__(self.__OnClickTargetDetailsButton))
			target_details_button.Hide()
			self.target_details_button = target_details_button

			target_details_thinboard = TargetDetailsThinBoard(self)
			target_details_thinboard.Hide()
			self.target_details_thinboard = target_details_thinboard

		self.buttonDict = {}
		self.showingButtonList = []

		for btnId, localeAttr in self.BUTTON_CONFIG:
			button = ui.Button()
			button.SetParent(self)

			if app.IsRTL():
				button.SetUpVisual("d:/ymir work/ui/public/Small_Button_01.sub")
				button.SetOverVisual("d:/ymir work/ui/public/Small_Button_02.sub")
				button.SetDownVisual("d:/ymir work/ui/public/Small_Button_03.sub")
			else:
				button.SetUpVisual("d:/ymir work/ui/public/small_thin_button_01.sub")
				button.SetOverVisual("d:/ymir work/ui/public/small_thin_button_02.sub")
				button.SetDownVisual("d:/ymir work/ui/public/small_thin_button_03.sub")

			button.SetWindowHorizontalAlignCenter()
			button.SetText(getattr(localeInfo, localeAttr, localeAttr))
			button.Hide()
			self.buttonDict[btnId] = button
			self.showingButtonList.append(button)

		self.buttonDict[self.BTN_WHISPER].SetEvent(ui.__mem_func__(self.OnWhisper))
		self.buttonDict[self.BTN_EXCHANGE].SetEvent(ui.__mem_func__(self.OnExchange))
		self.buttonDict[self.BTN_FIGHT].SetEvent(ui.__mem_func__(self.OnPVP))
		self.buttonDict[self.BTN_ACCEPT_FIGHT].SetEvent(ui.__mem_func__(self.OnPVP))
		self.buttonDict[self.BTN_AVENGE].SetEvent(ui.__mem_func__(self.OnPVP))
		self.buttonDict[self.BTN_FRIEND].SetEvent(ui.__mem_func__(self.OnAppendToMessenger))
		self.buttonDict[self.BTN_INVITE_PARTY].SetEvent(ui.__mem_func__(self.OnPartyInvite))
		self.buttonDict[self.BTN_LEAVE_PARTY].SetEvent(ui.__mem_func__(self.OnPartyExit))
		self.buttonDict[self.BTN_EXCLUDE].SetEvent(ui.__mem_func__(self.OnPartyRemove))

		self.buttonDict[self.BTN_INVITE_GUILD].SAFE_SetEvent(self.__OnGuildAddMember)
		self.buttonDict[self.BTN_REMOVE_GUILD].SAFE_SetEvent(self.__OnGuildRemoveMember)
		self.buttonDict[self.BTN_DISMOUNT].SAFE_SetEvent(self.__OnDismount)
		self.buttonDict[self.BTN_EXIT_OBSERVER].SAFE_SetEvent(self.__OnExitObserver)
		self.buttonDict[self.BTN_VIEW_EQUIPMENT].SAFE_SetEvent(self.__OnViewEquipment)
		self.buttonDict[self.BTN_REQUEST_ENTER_PARTY].SAFE_SetEvent(self.__OnRequestParty)
		self.buttonDict[self.BTN_BUILDING_DESTROY].SAFE_SetEvent(self.__OnDestroyBuilding)
		self.buttonDict[self.BTN_EMOTION_ALLOW].SAFE_SetEvent(self.__OnEmotionAllow)

		self.buttonDict[self.BTN_VOTE_BLOCK_CHAT].SetEvent(ui.__mem_func__(self.__OnVoteBlockChat))

		self.name = name
		self.hpGauge = hpGauge
		self.closeButton = closeButton
		self.nameString = 0
		self.nameLength = 0
		self.vid = 0
		self.eventWhisper = None
		self.isShowButton = False

		self.__Initialize()
		self.ResetTargetBoard()

	def __del__(self):
		ui.ThinBoard.__del__(self)

		print("===================================================== DESTROYED TARGET BOARD")

	def __Initialize(self):
		self.nameString = ""
		self.nameLength = 0
		self.vid = 0
		self.isShowButton = False
		if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
			self.race_vnum = 0

	def Destroy(self):
		self.eventWhisper = None
		self.closeButton = None
		self.showingButtonList = None
		self.buttonDict = None
		self.name = None
		self.hpGauge = None
		if getattr(app, "ENABLE_ELEMENTAL_TARGET", 0):
			self.elementImage = None
		if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
			self.target_details_button = None
			if getattr(self, "target_details_thinboard", None):
				self.target_details_thinboard.Destroy()
				self.target_details_thinboard = None
		self.__Initialize()

	if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
		def RefreshMonsterInfoBoard(self):
			if self.target_details_thinboard and self.target_details_thinboard.IsShow():
				self.target_details_thinboard.Refresh()

		def __OnClickTargetDetailsButton(self):
			if not self.target_details_thinboard:
				return
			net.RequestTargetInfo(self.vid)
			if self.target_details_thinboard.IsShow():
				self.target_details_thinboard.Close()
			else:
				self.target_details_thinboard.Open(self.race_vnum)

	def OnPressedCloseButton(self):
		player.ClearTarget()
		self.Close()

	def Close(self):
		self.__Initialize()
		if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
			if getattr(self, "target_details_thinboard", None):
				self.target_details_thinboard.Close()
		self.Hide()

	def Open(self, vid, name):
		if vid:
			if not constInfo.GET_VIEW_OTHER_EMPIRE_PLAYER_TARGET_BOARD():
				if not player.IsSameEmpire(vid):
					self.Hide()
					return

			if vid != self.GetTargetVID():
				self.ResetTargetBoard()
				self.SetTargetVID(vid)
				self.SetTargetName(name)

			if player.IsMainCharacterIndex(vid):
				self.__ShowMainCharacterMenu()		
			elif chr.INSTANCE_TYPE_BUILDING == chr.GetInstanceType(self.vid):
				self.Hide()
			else:
				self.RefreshButton()
				self.Show()
		else:
			self.HideAllButton()
			self.__ShowButton(self.BTN_WHISPER)
			self.__ShowButton(self.BTN_VOTE_BLOCK_CHAT)
			self.__ArrangeButtonPosition()
			self.SetTargetName(name)
			self.Show()
			
	def Refresh(self):
		if self.IsShow():
			if self.IsShowButton():			
				self.RefreshButton()		

	def RefreshByVID(self, vid):
		if vid == self.GetTargetVID():			
			self.Refresh()
			
	def RefreshByName(self, name):
		if name == self.GetTargetName():
			self.Refresh()

	def __ShowMainCharacterMenu(self):
		canShow=0

		self.HideAllButton()

		if player.IsMountingHorse():
			self.__ShowButton(self.BTN_DISMOUNT)
			canShow=1

		if player.IsObserverMode():
			self.__ShowButton(self.BTN_EXIT_OBSERVER)
			canShow=1

		if canShow:
			self.__ArrangeButtonPosition()
			self.Show()
		else:
			self.Hide()
			
	def __ShowNameOnlyMenu(self):
		self.HideAllButton()

	def SetWhisperEvent(self, event):
		self.eventWhisper = event

	def UpdatePosition(self):
		self.SetPosition(wndMgr.GetScreenWidth() // 2 - self.GetWidth() // 2, 10)

	def ResetTargetBoard(self):

		for btn in list(self.buttonDict.values()):
			btn.Hide()

		self.__Initialize()

		self.name.SetPosition(0, 13)
		self.name.SetHorizontalAlignCenter()
		self.name.SetWindowHorizontalAlignCenter()
		self.hpGauge.Hide()
		if getattr(app, "ENABLE_ELEMENTAL_TARGET", 0) and getattr(self, "elementImage", None):
			self.elementImage.Hide()
		if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
			self.target_details_button.Hide()
			if getattr(self, "target_details_thinboard", None):
				self.target_details_thinboard.Close()
		self.SetSize(250, 40)

	def SetTargetVID(self, vid):
		self.vid = vid

	if getattr(app, "ENABLE_ELEMENTAL_TARGET", 0):
		def SetRaceElement(self, vid):
			if not getattr(self, "elementImage", None):
				return
			mobVnum = nonplayer.GetVnumByVID(vid)
			imagePath = GetElementalFilename(mobVnum)
			if imagePath:
				self.elementImage.LoadImage(imagePath)
				self.elementImage.SetPosition(-self.elementImage.GetWidth(), 0)
				self.elementImage.Show()
			else:
				self.elementImage.Hide()

	def SetEnemyVID(self, vid):
		self.SetTargetVID(vid)

		if getattr(app, "ENABLE_ELEMENTAL_TARGET", 0):
			self.SetRaceElement(vid)

		name = chr.GetNameByVID(vid)
		level = nonplayer.GetLevelByVID(vid)
		grade = nonplayer.GetGradeByVID(vid)

		nameFront = ""
		if -1 != level:
			nameFront += "Lv." + str(level) + " "
		if grade in self.GRADE_NAME:
			nameFront += "(" + self.GRADE_NAME[grade] + ") "

		self.SetTargetName(nameFront + name)

		if getattr(app, "ENABLE_SEND_TARGET_INFO", 0):
			race_vnum = nonplayer.GetRaceByVID(vid)
			if race_vnum >= 101:
				self.race_vnum = race_vnum
				text_width, text_height = self.name.GetTextSize()
				self.target_details_button.SetPosition(text_width + 25, 12)
				self.target_details_button.SetWindowHorizontalAlignLeft()
				self.target_details_button.Show()

	def GetTargetVID(self):
		return self.vid

	def GetTargetName(self):
		return self.nameString

	def SetTargetName(self, name):
		self.nameString = name
		self.nameLength = len(name)
		self.name.SetText(name)

	def SetHP(self, hpPercentage):
		if not self.hpGauge.IsShow():

			self.SetSize(200 + 7 * self.nameLength, self.GetHeight())

			if app.IsRTL():
				self.name.SetPosition( self.GetWidth()-23, 13)
			else:
				self.name.SetPosition(23, 13)

			self.name.SetWindowHorizontalAlignLeft()
			self.name.SetHorizontalAlignLeft()
			self.hpGauge.Show()
			self.UpdatePosition()

		self.hpGauge.SetPercentage(hpPercentage, 100)

	def ShowDefaultButton(self):

		self.isShowButton = True
		self.showingButtonList.append(self.buttonDict[self.BTN_WHISPER])
		self.showingButtonList.append(self.buttonDict[self.BTN_EXCHANGE])
		self.showingButtonList.append(self.buttonDict[self.BTN_FIGHT])
		self.showingButtonList.append(self.buttonDict[self.BTN_EMOTION_ALLOW])
		for button in self.showingButtonList:
			button.Show()

	def HideAllButton(self):
		self.isShowButton = False
		for button in self.showingButtonList:
			button.Hide()
		self.showingButtonList = []

	def __ShowButton(self, name):

		if name not in self.buttonDict:
			return

		self.buttonDict[name].Show()
		self.showingButtonList.append(self.buttonDict[name])

	def __HideButton(self, name):

		if name not in self.buttonDict:
			return

		button = self.buttonDict[name]
		button.Hide()

		for btnInList in self.showingButtonList:
			if btnInList == button:
				self.showingButtonList.remove(button)
				break

	def OnWhisper(self):
		if None != self.eventWhisper:
			self.eventWhisper(self.nameString)

	def OnExchange(self):
		net.SendExchangeStartPacket(self.vid)

	def OnPVP(self):
		net.SendChatPacket("/pvp %d" % (self.vid))

	def OnAppendToMessenger(self):
		net.SendMessengerAddByVIDPacket(self.vid)

	def OnPartyInvite(self):
		net.SendPartyInvitePacket(self.vid)

	def OnPartyExit(self):
		net.SendPartyExitPacket()

	def OnPartyRemove(self):
		net.SendPartyRemovePacket(self.vid)

	def __OnGuildAddMember(self):
		net.SendGuildAddMemberPacket(self.vid)

	def __OnGuildRemoveMember(self):
		self.questionDialog = uiCommon.QuestionDialog()
		self.questionDialog.SetText(localeInfo.GUILD_REMOVE_MEMBER_QUESTION)
		self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.__OnGuildRemoveMemberAccept))
		self.questionDialog.SetCancelEvent(ui.__mem_func__(self.__OnGuildRemoveMemberClose))
		self.questionDialog.Open()

	def __OnGuildRemoveMemberAccept(self):
		net.SendGuildRemoveMemberPacket(self.nameString)
		self.__OnGuildRemoveMemberClose()
  
	def __OnGuildRemoveMemberClose(self):
		self.questionDialog.Close()
		self.questionDialog = None
		return True

	def __OnDismount(self):
		net.SendChatPacket("/unmount")

	def __OnExitObserver(self):
		net.SendChatPacket("/observer_exit")

	def __OnViewEquipment(self):
		net.SendChatPacket("/view_equip " + str(self.vid))

	def __OnRequestParty(self):
		net.SendChatPacket("/party_request " + str(self.vid))

	def __OnDestroyBuilding(self):
		net.SendChatPacket("/build d %d" % (self.vid))

	def __OnEmotionAllow(self):
		net.SendChatPacket("/emotion_allow %d" % (self.vid))
		
	def __OnVoteBlockChat(self):
		cmd = "/vote_block_chat %s" % (self.nameString)
		net.SendChatPacket(cmd)

	def OnPressEscapeKey(self):
		self.OnPressedCloseButton()
		return True

	def IsShowButton(self):
		return self.isShowButton

	def RefreshButton(self):
		self.HideAllButton()

		if chr.INSTANCE_TYPE_BUILDING == chr.GetInstanceType(self.vid):
			#self.__ShowButton(self.BTN_BUILDING_DESTROY)
			#self.__ArrangeButtonPosition()
			return
		
		if player.IsPVPInstance(self.vid) or player.IsObserverMode():
			# PVP_INFO_SIZE_BUG_FIX
			self.SetSize(200 + 7 * self.nameLength, 40)
			self.UpdatePosition()
			# END_OF_PVP_INFO_SIZE_BUG_FIX			
			return	

		self.ShowDefaultButton()

		def isGuildMaster(name):
			guildMasterName = guild.GetGuildMasterName()
			return guildMasterName == name

		def isGuildMember(name, vid):
			return guild.IsMemberByName(name) and chr.GetGuildID(vid) != 0
	
		def isNotGuildMember(name, vid):
			return not guild.IsMemberByName(name) and chr.GetGuildID(vid) == 0
  
		guildAuthorityButtons = {
			guild.AUTH_ADD_MEMBER: {
				"btn": self.BTN_INVITE_GUILD,
				"condition": lambda: isNotGuildMember(self.nameString, self.vid),
			},
			guild.AUTH_REMOVE_MEMBER: {
				"btn": self.BTN_REMOVE_GUILD,
				"condition": lambda: isGuildMember(self.nameString, self.vid) and not isGuildMaster(self.nameString),
			},
		}

		for guildAuthority, guildButton in guildAuthorityButtons.items():
			hasAuthority = guild.MainPlayerHasAuthority(guildAuthority)
			satisfiesCondition = guildButton["condition"]()
			if hasAuthority and satisfiesCondition:
				self.__ShowButton(guildButton["btn"])

		if not messenger.IsFriendByName(self.nameString):
			self.__ShowButton(self.BTN_FRIEND)

		if player.IsPartyMember(self.vid):

			self.__HideButton(self.BTN_FIGHT)

			if player.IsPartyLeader(self.vid):
				self.__ShowButton(self.BTN_LEAVE_PARTY)
			elif player.IsPartyLeader(player.GetMainCharacterIndex()):
				self.__ShowButton(self.BTN_EXCLUDE)

		else:
			if player.IsPartyMember(player.GetMainCharacterIndex()):
				if player.IsPartyLeader(player.GetMainCharacterIndex()):
					self.__ShowButton(self.BTN_INVITE_PARTY)
			else:
				if chr.IsPartyMember(self.vid):
					self.__ShowButton(self.BTN_REQUEST_ENTER_PARTY)
				else:
					self.__ShowButton(self.BTN_INVITE_PARTY)

			if player.IsRevengeInstance(self.vid):
				self.__HideButton(self.BTN_FIGHT)
				self.__ShowButton(self.BTN_AVENGE)
			elif player.IsChallengeInstance(self.vid):
				self.__HideButton(self.BTN_FIGHT)
				self.__ShowButton(self.BTN_ACCEPT_FIGHT)
			elif player.IsCantFightInstance(self.vid):
				self.__HideButton(self.BTN_FIGHT)

			if not player.IsSameEmpire(self.vid):
				self.__HideButton(self.BTN_INVITE_PARTY)
				self.__HideButton(self.BTN_FRIEND)
				self.__HideButton(self.BTN_FIGHT)

		distance = player.GetCharacterDistance(self.vid)
		if distance > self.EXCHANGE_LIMIT_RANGE:
			self.__HideButton(self.BTN_EXCHANGE)
			self.__ArrangeButtonPosition()

		self.__ArrangeButtonPosition()

	def __ArrangeButtonPosition(self):
		showingButtonCount = len(self.showingButtonList)

		pos = -(showingButtonCount // 2) * 68

		if 0 == showingButtonCount % 2:
			pos += 34

		for button in self.showingButtonList:
			button.SetPosition(pos, 33)
			pos += 68

		self.SetSize(max(150, showingButtonCount * 75), 65)
		self.UpdatePosition()

	def OnUpdate(self):
		if self.isShowButton:

			exchangeButton = self.buttonDict[self.BTN_EXCHANGE]
			distance = player.GetCharacterDistance(self.vid)

			if distance < 0:
				return

			if exchangeButton.IsShow():
				if distance > self.EXCHANGE_LIMIT_RANGE:
					self.RefreshButton()

			else:
				if distance < self.EXCHANGE_LIMIT_RANGE:
					self.RefreshButton()

	def __OnReviveQustionDialog(self):
		net.SendChatPacket("/revivedialog %d" % (self.vid))

	def OpenReviveDialog(self, vid, itemcount):
		self.questionDialog = uiCommon.QuestionDialog2()
		if player.IsMainCharacterIndex(vid):
			t1 = getattr(localeInfo, "REVIVE_SELF_QUESTION1", "Kendini burada diriltmek istiyor musun?")
			t2 = getattr(localeInfo, "REVIVE_SELF_QUESTION2", "Gerekli Prizma: %d") % (itemcount)
		else:
			t1 = getattr(localeInfo, "REVIVE_QUESTION1", "%s karakterini diriltmek istiyor musun?") % chr.GetNameByVID(vid)
			t2 = getattr(localeInfo, "REVIVE_QUESTION2", "Gerekli Prizma: %d") % (itemcount)

		self.questionDialog.SetText1(t1)
		self.questionDialog.SetText2(t2)
		self.questionDialog.SetAcceptEvent(lambda arg=vid: self.OnRivive(arg))
		self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnQuestionDialogClose))
		self.questionDialog.Open()

	def OnRivive(self, virId):
		net.SendChatPacket("/revive %d" % (virId))
		self.OnQuestionDialogClose()

	def OnQuestionDialogClose(self):
		if self.questionDialog:
			self.questionDialog.Close()
			self.questionDialog = None
		return True

TargetBoard._RebuildLocaleStrings()
localeInfo.RegisterReloadCallback(TargetBoard._RebuildLocaleStrings)
