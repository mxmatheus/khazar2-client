# Official-Cube-Renewal UI wired to Khazar2's Python 3.14 cube_renewal module & K-inventory totals.
import ui
import app
import player
import localeInfo
import item
import cube_renewal

CUBE_IMG = "d:/ymir work/ui/game/cube/"


class OfficialCubeRow(ui.Window):
	ROW_HEIGHT = 20

	def __init__(self, parent, y):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(0, y)
		self.SetSize(306, self.ROW_HEIGHT)
		self.action = None

		self.bgTab1 = ui.ImageBox()
		self.bgTab1.SetParent(self)
		self.bgTab1.AddFlag("not_pick")
		self.bgTab1.LoadImage(CUBE_IMG + "cube_menu_tab1.sub")
		self.bgTab1.SetPosition(0, 1)

		self.bgTab2 = ui.ImageBox()
		self.bgTab2.SetParent(self)
		self.bgTab2.AddFlag("not_pick")
		self.bgTab2.LoadImage(CUBE_IMG + "cube_menu_tab2.sub")
		self.bgTab2.SetPosition(14, 1)

		self.bgTab3Def = ui.ImageBox()
		self.bgTab3Def.SetParent(self)
		self.bgTab3Def.AddFlag("not_pick")
		self.bgTab3Def.LoadImage(CUBE_IMG + "cube_menu_tab3_default.sub")
		self.bgTab3Def.SetPosition(28, 1)

		self.bgTab3Sel = ui.ImageBox()
		self.bgTab3Sel.SetParent(self)
		self.bgTab3Sel.AddFlag("not_pick")
		self.bgTab3Sel.LoadImage(CUBE_IMG + "cube_menu_tab3_select.sub")
		self.bgTab3Sel.SetPosition(28, 1)

		self.iconT1Plus = ui.ImageBox()
		self.iconT1Plus.SetParent(self)
		self.iconT1Plus.AddFlag("not_pick")
		self.iconT1Plus.LoadImage(CUBE_IMG + "cube_menu_tab1_plus.sub")
		self.iconT1Plus.SetPosition(5, 4)

		self.iconT1Minus = ui.ImageBox()
		self.iconT1Minus.SetParent(self)
		self.iconT1Minus.AddFlag("not_pick")
		self.iconT1Minus.LoadImage(CUBE_IMG + "cube_menu_tab1_minus.sub")
		self.iconT1Minus.SetPosition(5, 4)

		self.iconT2Plus = ui.ImageBox()
		self.iconT2Plus.SetParent(self)
		self.iconT2Plus.AddFlag("not_pick")
		self.iconT2Plus.LoadImage(CUBE_IMG + "cube_menu_tab2_plus.sub")
		self.iconT2Plus.SetPosition(20, 5)

		self.iconT2Minus = ui.ImageBox()
		self.iconT2Minus.SetParent(self)
		self.iconT2Minus.AddFlag("not_pick")
		self.iconT2Minus.LoadImage(CUBE_IMG + "cube_menu_tab2_minus.sub")
		self.iconT2Minus.SetPosition(20, 5)

		self.label = ui.TextLine()
		self.label.SetParent(self)
		self.label.AddFlag("not_pick")
		self.label.SetPosition(24, 3)
		self.label.Show()

	def _hideAllBgs(self):
		self.bgTab1.Hide()
		self.bgTab2.Hide()
		self.bgTab3Def.Hide()
		self.bgTab3Sel.Hide()
		self.iconT1Plus.Hide()
		self.iconT1Minus.Hide()
		self.iconT2Plus.Hide()
		self.iconT2Minus.Hide()

	def Display(self, depth, text, isExpanded, selected, action):
		self.action = action
		self._hideAllBgs()

		if depth == 0:
			self.bgTab1.Show()
			if isExpanded:
				self.iconT1Minus.Show()
			else:
				self.iconT1Plus.Show()
			self.label.SetPosition(22, 3)
			self.label.SetPackedFontColor(0xfff5e5c4)
		elif depth == 1:
			self.bgTab2.Show()
			if isExpanded:
				self.iconT2Minus.Show()
			else:
				self.iconT2Plus.Show()
			self.label.SetPosition(34, 3)
			self.label.SetPackedFontColor(0xffe0b669)
		else:
			if selected:
				self.bgTab3Sel.Show()
				self.label.SetPackedFontColor(0xfffff2c6)
			else:
				self.bgTab3Def.Show()
				self.label.SetPackedFontColor(0xffeee9e1)
			self.label.SetPosition(45, 3)

		self.label.SetText(text)
		self.Show()

	def OnMouseLeftButtonUp(self):
		if self.action:
			self.action()


class CubeRenewalWindows(ui.ScriptWindow):
	MAX_BATCH = 99
	MAX_SLOTS = 24
	MAX_VISIBLE_ROWS = 12

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.nextCheck = 0
		self.tooltipItem = None
		self.isUsable = False
		self.rows = []
		self.cubeResultInfos = []
		self.cubeMaterialInfos = {}
		self.recipeDetails = {}
		self.recipeRows = []
		self.expanded = set()
		self.selected = None
		self.quantity = 1
		self.inventory = {}
		self.lastGold = 0
		self.ready = False
		self.requiredSlots = 0
		self.xShopStart = 0
		self.yShopStart = 0

	def LoadWindow(self):
		ui.PythonScriptLoader().LoadScriptFile(self, "UIScript/CubeRenewalWindow.py")
		self.board = self.GetChild("board")
		self.board.SetCloseEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.GetChild("CancelButton").SetEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.accept = self.GetChild("AcceptButton")
		self.accept.SetEvent(ui.__mem_func__(self.__OnAcceptButtonClick))
		self.scroll = self.GetChild("cube_list_scroll_bar")
		self.scroll.SetScrollEvent(ui.__mem_func__(self.__RefreshRows))
		self.scroll.SetScrollStep(0.1)

		listContainer = self.GetChild("item_list_window")
		self.rows = [OfficialCubeRow(listContainer, index * OfficialCubeRow.ROW_HEIGHT) for index in range(self.MAX_VISIBLE_ROWS)]

		self.result = self.GetChild("result")
		self.result.SetOverInItemEvent(ui.__mem_func__(self.__OverResult))
		self.result.SetOverOutItemEvent(ui.__mem_func__(self.__HideTooltip))

		self.materials = []
		self.counts = []
		for i in range(5):
			slot = self.GetChild("material%d" % i)
			slot.SetOverInItemEvent(lambda unused, index=i: self.__OverMaterial(index))
			slot.SetOverOutItemEvent(ui.__mem_func__(self.__HideTooltip))
			self.materials.append(slot)
			self.counts.append(self.GetChild("count%d" % i))

		self.amount = self.GetChild("amount")
		self.amount.CanEdit(False)
		self.amount.SetReturnEvent(ui.__mem_func__(self.AceptInputItem))
		self.money = self.GetChild("NeedMoney")
		self.GetChild("qty_sub_button").SetEvent(ui.__mem_func__(self.__ChangeQuantity), -1)
		self.GetChild("qty_add_button").SetEvent(ui.__mem_func__(self.__ChangeQuantity), 1)

	def SetItemToolTip(self, itemTooltip):
		self.tooltipItem = itemTooltip

	def Destroy(self):
		self.ClearDictionary()
		self.rows = []
		self.materials = []
		self.counts = []
		self.tooltipItem = None

	def Open(self):
		self.cubeResultInfos = []
		self.cubeMaterialInfos = {}
		self.recipeDetails = {}
		self.recipeRows = []
		self.expanded.clear()
		self.selected = None
		self.quantity = 1
		self.inventory = {}
		self.scroll.SetPos(0)
		self.BINARY_CUBE_RENEWAL_LOADING()
		self.isUsable = True
		self.xShopStart, self.yShopStart, z = player.GetMainCharacterPosition()
		self.SetCenterPosition()
		self.Refresh()
		self.Show()
		self.SetTop()

	def Close(self):
		self.__HideTooltip()
		if self.amount and self.amount.IsFocus():
			self.amount.KillFocus()
		self.isUsable = False
		self.Hide()

	def __OnCloseButtonClick(self):
		if self.isUsable:
			cube_renewal.CubeRenewalClose()
		self.Close()

	def OnPressEscapeKey(self):
		self.__OnCloseButtonClick()
		return True

	def BINARY_CUBE_RENEWAL_LOADING(self):
		for index in range(cube_renewal.CountDates()):
			row = cube_renewal.GetDates(index)
			self.cubeResultInfos.append((row[0], row[1]))
			self.recipeDetails[index] = (row[13], row[14])
			self.cubeMaterialInfos[index] = [[(row[i], row[i + 1])] if row[i] else []
				for i in range(3, 13, 2)]

	def __BuildRecipes(self):
		groups = {}
		for index, (vnum, count) in enumerate(self.cubeResultInfos):
			item.SelectItem(vnum)
			kind = item.GetItemType()
			if kind == item.ITEM_TYPE_WEAPON:
				category = localeInfo.CUBE_WEAPONS
			elif kind == item.ITEM_TYPE_METIN:
				category = localeInfo.CUBE_STONES
			elif kind == item.ITEM_TYPE_ARMOR:
				if item.GetItemSubType() == item.ARMOR_HEAD:
					category = localeInfo.PRIVATESHOPSEARCH_HEAD
				else:
					category = localeInfo.CUBE_ARMOR if item.GetItemSubType() == item.ARMOR_BODY else localeInfo.CUBE_JEWELS
			else:
				category = localeInfo.CUBE_OTHER
			name = item.GetItemName()
			base, sep, level = name.rpartition("+")
			family = base.strip() if sep and level.isdigit() else name
			groups.setdefault(category, {}).setdefault(family, []).append((index, name))

		self.recipeRows = []
		for category, families in groups.items():
			catKey = (category,)
			catOpen = catKey in self.expanded
			self.recipeRows.append((0, category, catOpen, False, lambda k=catKey: self.__Toggle(k)))
			if not catOpen:
				continue
			for family, variants in families.items():
				famKey = (category, family)
				famOpen = famKey in self.expanded
				self.recipeRows.append((1, family, famOpen, False, lambda k=famKey: self.__Toggle(k)))
				if not famOpen:
					continue
				for index, name in variants:
					percent = self.recipeDetails.get(index, (0, None))[1]
					if percent is not None:
						name += "  (%d%%)" % percent
					self.recipeRows.append((2, name, False, index == self.selected, lambda i=index: self.__Select(i)))

	def __Toggle(self, key):
		if key in self.expanded:
			self.expanded.remove(key)
		else:
			self.expanded.add(key)
		self.__BuildRecipes()
		self.__RefreshRows()

	def __RefreshRows(self):
		overflow = max(0, len(self.recipeRows) - len(self.rows))
		if overflow:
			self.scroll.Show()
			self.scroll.SetScrollStep(1.0 / overflow)
		else:
			self.scroll.Hide()
		start = int(self.scroll.GetPos() * overflow + 0.5)
		for offset, row in enumerate(self.rows):
			if start + offset < len(self.recipeRows):
				row.Display(*self.recipeRows[start + offset])
			else:
				row.Hide()

	def OnRunMouseWheel(self, delta):
		if delta > 0:
			self.scroll.OnUp()
		else:
			self.scroll.OnDown()
		return True

	def __Select(self, index):
		if self.amount.IsFocus():
			self.amount.KillFocus()
		self.selected = index
		self.quantity = 1
		self.__HideTooltip()
		self.Refresh()

	def AceptInputItem(self):
		if self.selected is None:
			return
		if self.amount.IsFocus():
			self.amount.KillFocus()
		text = self.amount.GetText()
		value = int(text) if text.isdecimal() else 1
		self.quantity = max(1, min(self.MAX_BATCH, value))
		self.__UpdateDetails()

	def __ChangeQuantity(self, direction):
		if self.selected is not None:
			self.AceptInputItem()
			self.quantity = max(1, min(self.MAX_BATCH, self.quantity + direction))
			self.__UpdateDetails()

	def __InventoryCells(self):
		yield from range(player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT)
		for kind in ("UPGRADE_ITEMS", "STONE", "SKILL_BOOK", "BOX", "EFSUN", "CICEK"):
			start = getattr(item, kind + "_INVENTORY_SLOT_START", None)
			if start is not None:
				yield from range(start, start + getattr(player, kind + "_INVENTORY_SLOT_COUNT", 0))

	def __ReadInventory(self):
		stock = {}
		for cell in self.__InventoryCells():
			vnum = player.GetItemIndex(cell)
			if vnum:
				stock.setdefault(vnum, []).append((cell, player.GetItemCount(cell)))
		return stock

	def Refresh(self):
		self.__BuildRecipes()
		self.__RefreshRows()
		self.inventory = self.__ReadInventory() if self.selected is not None else {}
		self.__UpdateDetails()

	def __UpdateDetails(self):
		self.result.ClearSlot(0)
		for slot, label in zip(self.materials, self.counts):
			slot.ClearSlot(0)
			label.SetText("")
		self.lastGold = player.GetElk()
		self.ready = False
		self.accept.Disable()
		self.amount.CanEdit(self.selected is not None)
		if not self.amount.IsFocus():
			self.amount.SetText(str(self.quantity))
		self.money.SetText("")
		self.requiredSlots = 0
		if self.selected is None:
			return
		vnum, count = self.cubeResultInfos[self.selected]
		self.result.SetItemSlot(0, vnum, count * self.quantity)
		self.result.RefreshSlot()
		gold = self.recipeDetails.get(self.selected, (0, None))[0] * self.quantity
		self.money.SetText(localeInfo.NumberToMoneyString(gold))
		self.money.SetPackedFontColor(0xffe9c484 if player.GetElk() >= gold else 0xffef8174)
		groups = self.cubeMaterialInfos.get(self.selected, [])
		ready = bool(groups) and player.GetElk() >= gold
		for slot, label, options in zip(self.materials, self.counts, groups):
			if not options:
				continue
			for material, amount in options:
				needed = amount * self.quantity
				stacks = self.inventory.get(material, [])
				available = sum(count for cell, count in stacks)
				if available >= needed:
					break
			slot.SetItemSlot(0, material, needed)
			slot.RefreshSlot()
			label.SetText("%d/%d" % (available, needed))
			label.SetPackedFontColor(0xff92cda7 if available >= needed else 0xffef8174)
			ready = ready and available >= needed
			for cell, count in stacks:
				if needed <= 0:
					break
				self.requiredSlots += 1
				needed -= count
		if ready and self.requiredSlots <= self.MAX_SLOTS:
			self.ready = True
			self.accept.Enable()

	def __OverResult(self, unused):
		if self.selected is not None:
			self.tooltipItem.SetItemToolTip(self.cubeResultInfos[self.selected][0])

	def __OverMaterial(self, index):
		if self.selected is None:
			return
		groups = self.cubeMaterialInfos.get(self.selected, [])
		if not groups or not groups[index]:
			return
		self.tooltipItem.ClearToolTip()
		for vnum, count in groups[index]:
			item.SelectItem(vnum)
			self.tooltipItem.AppendTextLine("%s  x%d" % (item.GetItemName(), count * self.quantity))
		self.tooltipItem.Show()

	def __HideTooltip(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def __OnAcceptButtonClick(self):
		if self.selected is None:
			return
		self.inventory = self.__ReadInventory()
		self.AceptInputItem()
		if self.ready:
			cube_renewal.CubeRenewalMakeItem(self.selected, self.quantity)

	def OnUpdate(self):
		x, y, z = player.GetMainCharacterPosition()
		if abs(x - self.xShopStart) > 1000 or abs(y - self.yShopStart) > 1000:
			self.__OnCloseButtonClick()
			return
		if self.selected is not None and app.GetTime() >= self.nextCheck:
			self.nextCheck = app.GetTime() + 0.3
			stock = self.__ReadInventory()
			if stock != self.inventory or self.lastGold != player.GetElk():
				self.inventory = stock
				self.__UpdateDetails()
