import ui
import app
import net
import mouseModule
import player
import localeInfo
import item
import grp
import uiToolTip

class CubeResultWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/CubeResultWindow.py")
		except:
			import exception
			exception.Abort("CubeResultWindow.LoadDialog.LoadScript")

		try:
			GetObject=self.GetChild
			self.titleBar = GetObject("TitleBar")
			self.btnClose = GetObject("CloseButton")
			self.cubeSlot = GetObject("CubeSlot")

		except:
			import exception
			exception.Abort("CubeWindow.LoadDialog.BindObject")

		self.cubeSlot.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInItem))
		self.cubeSlot.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutItem))
		self.titleBar.SetCloseEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.btnClose.SetEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.itemVnum = 0

	def Destroy(self):
		self.ClearDictionary()
		self.titleBar = None
		self.btnClose = None
		self.cubeSlot = None
		self.tooltipItem = None
		self.itemVnum = 0

	def SetItemToolTip(self, tooltipItem):
		self.tooltipItem = tooltipItem

	def SetCubeResultItem(self, itemVnum, count):
		self.itemVnum = itemVnum

		if 0 == count:
			count = 1

		self.cubeSlot.SetItemSlot(0, itemVnum, count)

	def Open(self):
		self.Show()

	def Close(self):
		self.Hide()

	def __OnCloseButtonClick(self):
		self.Close()

	def __OnOverInItem(self, slotIndex):
		if self.tooltipItem:
			if 0 != self.itemVnum:
				self.tooltipItem.SetItemToolTip(self.itemVnum)

	def __OnOverOutItem(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def OnPressEscapeKey(self):
		if 0 != self.eventClose:
			self.eventClose()
		return True


class RecipeRow(ui.Bar):
	def __init__(self, parent, y):
		ui.Bar.__init__(self)
		self.SetParent(parent)
		self.y = y
		self.label = ui.TextLine()
		self.label.SetParent(self)
		self.label.AddFlag("not_pick")
		self.label.SetPosition(10, 5)
		self.label.Show()

	def Display(self, depth, text, selected, action):
		self.action = action
		self.SetPosition(16 + 18 * depth, self.y)
		self.SetSize(364 - 18 * depth, 24)
		self.SetColor(0xff604f37 if selected else (0xff402d20, 0xff262321, 0xff303035)[depth])
		self.label.SetPackedFontColor((0xfff5e5c4, 0xffe0b669, 0xffeee9e1)[depth])
		self.label.SetText(text)
		self.Show()

	def OnMouseLeftButtonUp(self):
		self.action()


class CubeWindow(ui.ScriptWindow):
	MAX_BATCH = 99
	MAX_SLOTS = 24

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
		self.registered = []
		self.inventory = {}

	def LoadWindow(self):
		ui.PythonScriptLoader().LoadScriptFile(self, "UIScript/CubeWindow.py")
		self.GetChild("TitleBar").SetCloseEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.GetChild("CancelButton").SetEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.accept = self.GetChild("AcceptButton")
		self.accept.SetEvent(ui.__mem_func__(self.__OnAcceptButtonClick))
		self.scroll = self.GetChild("contentScrollbar")
		self.scroll.SetScrollEvent(ui.__mem_func__(self.__RefreshRows))
		self.scroll.SetScrollStep(0.1)
		self.rows = [RecipeRow(self, 42 + index * 26) for index in range(12)]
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
		self.money = self.GetChild("NeedMoney")
		self.GetChild("minus").SetEvent(ui.__mem_func__(self.__ChangeQuantity), -1)
		self.GetChild("plus").SetEvent(ui.__mem_func__(self.__ChangeQuantity), 1)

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
		self.registered = []
		self.inventory = {}
		self.scroll.SetPos(0)
		self.isUsable = True
		self.xShopStart, self.yShopStart, z = player.GetMainCharacterPosition()
		self.SetCenterPosition()
		self.Refresh()
		self.Show()
		self.SetTop()

	def Close(self):
		self.__HideTooltip()
		self.isUsable = False
		self.Hide()

	def __OnCloseButtonClick(self):
		if self.isUsable:
			net.SendChatPacket("/cube close")
		self.Close()

	def OnPressEscapeKey(self):
		self.__OnCloseButtonClick()
		return True

	def AddCubeResultItem(self, itemVnum, count):
		self.cubeResultInfos.append((itemVnum, count))

	def SetRecipeDetails(self, index, gold, percent):
		self.recipeDetails[index] = (gold, percent)

	def AddMaterialInfo(self, itemIndex, orderIndex, itemVnum, itemCount):
		groups = self.cubeMaterialInfos.setdefault(itemIndex, [[], [], [], [], []])
		groups[orderIndex].append((itemVnum, itemCount))

	def __BuildRecipes(self):
		groups = {}
		for index, (vnum, count) in enumerate(self.cubeResultInfos):
			item.SelectItem(vnum)
			kind = item.GetItemType()
			if (3800 <= vnum <= 3869) or (3900 <= vnum <= 3959):
				category = "Kadim Silahlar"
			elif kind == item.ITEM_TYPE_WEAPON:
				category = localeInfo.CUBE_WEAPONS
			elif kind == item.ITEM_TYPE_METIN:
				category = localeInfo.CUBE_STONES
			elif kind == item.ITEM_TYPE_ARMOR:
				if item.GetItemSubType() == item.ARMOR_HEAD:
					category = "Kasklar"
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
			self.__AddBranch((category,), category)
			if (category,) not in self.expanded:
				continue
			for family, variants in families.items():
				key = (category, family)
				self.__AddBranch(key, family)
				if key not in self.expanded:
					continue
				for index, name in variants:
					percent = self.recipeDetails.get(index, (0, None))[1]
					if percent is not None:
						name += "  (%d%%)" % percent
					self.recipeRows.append((2, "•  " + name, index == self.selected, lambda i=index: self.__Select(i)))

	def __AddBranch(self, key, label):
		marker = "−  " if key in self.expanded else "+  "
		self.recipeRows.append((len(key) - 1, marker + label, False, lambda k=key: self.__Toggle(k)))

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
		self.selected = index
		self.quantity = 1
		self.__HideTooltip()
		self.Refresh()

	def __ChangeQuantity(self, direction):
		if self.selected is not None:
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
		self.amount.SetText(str(self.quantity))
		self.money.SetText("")
		self.requiredCells = []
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
				self.requiredCells.append(cell)
				needed -= count
		if ready and len(self.requiredCells) <= self.MAX_SLOTS:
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
			self.tooltipItem.AppendTextLine("%s  ×%d" % (item.GetItemName(), count * self.quantity))
		self.tooltipItem.Show()

	def __HideTooltip(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def UpdateInfo(self, gold, itemVnum, count):
		self.__UpdateDetails()

	def __OnAcceptButtonClick(self):
		self.inventory = self.__ReadInventory()
		self.__UpdateDetails()
		if self.ready and self.requiredCells:
			for slot in range(len(self.registered)):
				net.SendChatPacket("/cube del %d" % slot)
			self.registered = list(self.requiredCells)
			for slot, cell in enumerate(self.registered):
				net.SendChatPacket("/cube add %d %d" % (slot, cell))
			net.SendChatPacket("/cube make count %d" % self.quantity)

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

if __name__ == "__main__":

	import app
	import wndMgr
	import systemSetting
	import mouseModule
	import grp
	import ui
	import uiToolTip
	import localeInfo

	app.SetMouseHandler(mouseModule.mouseController)
	app.SetHairColorEnable(True)
	wndMgr.SetMouseHandler(mouseModule.mouseController)
	wndMgr.SetScreenSize(systemSetting.GetWidth(), systemSetting.GetHeight())
	app.Create(localeInfo.APP_TITLE, systemSetting.GetWidth(), systemSetting.GetHeight(), 1)
	mouseModule.mouseController.Create()

	class TestGame(ui.Window):
		def __init__(self):
			ui.Window.__init__(self)

			localeInfo.LoadLocaleData()

			self.tooltipItem = uiToolTip.ItemToolTip()
			self.tooltipItem.Hide()

			self.cubeWindow = CubeWindow()
			self.cubeWindow.LoadWindow()
			self.cubeWindow.SetItemToolTip(self.tooltipItem)
			self.cubeWindow.Open()

			self.cubeResultWindow = CubeResultWindow()
			self.cubeResultWindow.LoadWindow()
			self.cubeResultWindow.SetItemToolTip(self.tooltipItem)
			self.cubeResultWindow.SetCubeResultItem(27001, 1)
			self.cubeResultWindow.Open()

		def __del__(self):
			ui.Window.__del__(self)

		def OnUpdate(self):
			app.UpdateGame()

		def OnRender(self):
			app.RenderGame()
			grp.PopState()
			grp.SetInterfaceRenderState()

	game = TestGame()
	game.SetSize(systemSetting.GetWidth(), systemSetting.GetHeight())
	game.Show()

	app.Loop()
