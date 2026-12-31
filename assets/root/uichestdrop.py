import net
import app
import item
import player
import wndMgr
import mouseModule
import constInfo
import ui
import localeInfo

class ChestDropWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)

		self.tooltipItem = None
		self.currentChest = 0
		self.currentPage = 1
		self.invItemPos = (-1, -1)
		self.chestDrop = {}
		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/chestdropwindow.py")
		except Exception:
			import exception
			exception.Abort("ChestDropWindow.__LoadWindow.LoadObject")

		try:
			self.openItemSlot = self.GetChild("OpenItemSlot")
			self.SlotBG = self.GetChild("SlotBG")
			self.prevButton = self.GetChild("prev_button")
			self.nextButton = self.GetChild("next_button")
			self.openButton1 = self.GetChild("openButton1")
			self.openButton2 = self.GetChild("openButton2")
			self.openButton3 = self.GetChild("openButton3")
			self.openButton4 = self.GetChild("openButton4")
			self.closeButton = self.GetChild("TitleBar")
		except Exception:
			import exception
			exception.Abort("ChestDropWindow.__LoadWindow.BindObject")

		self.prevButton.SetEvent(ui.__mem_func__(self.OnClickPrevPage))
		self.nextButton.SetEvent(ui.__mem_func__(self.OnClickNextPage))

		self.openButton1.SetEvent(ui.__mem_func__(self.OnClickOpenButton), 1)
		self.openButton2.SetEvent(ui.__mem_func__(self.OnClickOpenButton), 2)
		self.openButton3.SetEvent(ui.__mem_func__(self.OnClickOpenButton), 3)
		self.openButton4.SetEvent(ui.__mem_func__(self.OnClickOpenButton), 4)

		self.closeButton.SetCloseEvent(ui.__mem_func__(self.Close))

		wndItem = ui.GridSlotWindow()
		wndItem.SetParent(self)
		wndItem.SetPosition(10, 100)
		wndItem.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
		wndItem.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
		wndItem.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))
		wndItem.ArrangeSlot(0, 10, 5, 32, 32, 0, 0)
		wndItem.RefreshSlot()
		wndItem.SetSlotBaseImage("d:/ymir work/ui/public/Slot_Base.sub", 1.0, 1.0, 1.0, 1.0)
		wndItem.Show()
		self.wndItem = wndItem
		self.pageTitle = ui.TextLine()
		self.pageTitle.SetParent(self)
		self.pageTitle.SetPosition(172, 80)
		self.pageTitle.SetHorizontalAlignCenter()
		self.currencyLines = []
		for index in range(5):
			line = ui.TextLine()
			line.SetParent(self)
			line.SetPosition(172, 110 + index * 28)
			line.SetHorizontalAlignCenter()
			self.currencyLines.append(line)

	def Close(self):
		self.OverOutItem()
		self.Hide()

	def Destroy(self):
		self.ClearDictionary()
		self.tooltipItem = None
		self.wndItem = None
		self.currentChest = 0
		self.currentPage = 1
		self.invItemPos = (-1, -1)
		self.chestDrop = {}

	def Open(self, invItemPos=-1):
		self.currentChest = 0
		self.currentPage = 1
		self.chestDrop = {}
		self.pageTitle.Hide()
		for line in self.currencyLines:
			line.Hide()
		self.SetTop()
		self.SetCenterPosition()
		self.Show()
		self.RefreshItemSlot()

	def SetItemToolTip(self, tooltip):
		self.tooltipItem = tooltip

	def AddChestDropItem(self, chestVnum, pos_window, pos_cell, pageIndex, slotIndex, itemVnum, itemCount):
		if chestVnum not in self.chestDrop:
			self.chestDrop[chestVnum] = {}
		if pageIndex not in self.chestDrop[chestVnum]:
			self.chestDrop[chestVnum][pageIndex] = {}
		if slotIndex in self.chestDrop[chestVnum][pageIndex]:
			cur = self.chestDrop[chestVnum][pageIndex][slotIndex]
			if cur[0] == itemVnum and cur[1] == itemCount:
				return
		self.chestDrop[chestVnum][pageIndex][slotIndex] = [itemVnum, itemCount]
		self.SetInvItemSlot(pos_window, pos_cell)

	def OnClickPrevPage(self):
		if self.currentChest in self.chestDrop and (self.currentPage - 1) in self.chestDrop[self.currentChest]:
			self.currentPage -= 1
			self.RefreshItemSlot()

	def OnClickNextPage(self):
		if self.currentChest in self.chestDrop and (self.currentPage + 1) in self.chestDrop[self.currentChest]:
			self.currentPage += 1
			self.RefreshItemSlot()

	def OnRunMouseWheel(self, a):
		if a > 0:
			self.OnClickPrevPage()
		else:
			self.OnClickNextPage()

	def OnClickOpenButton(self, arg):
		itemCount = 1
		if arg == 2:
			itemCount = 10
		elif arg == 3:
			itemCount = 50
		elif arg == 4:
			itemCount = 100

		window_type, cell = self.invItemPos
		if window_type == 0 or cell < 0:
			return

		itemCountCheck = player.GetItemCount(window_type, cell)
		if itemCountCheck <= 0:
			self.Close()
			return

		openCount = min(itemCount, itemCountCheck)
		for _ in range(openCount):
			net.SendItemUsePacket(window_type, cell)

		if player.GetItemIndex(window_type, cell) == 89019 and player.GetItemMetinSocket(window_type, cell, 0) > 1:
			return
		if itemCountCheck <= openCount:
			self.Close()

	def OnUpdate(self):
		if self.currentChest == 89019:
			window, cell = self.invItemPos
			if player.GetItemIndex(window, cell) != 89019:
				self.Close()
				return
			self.openItemSlot.SetSlotCount(0, player.GetItemMetinSocket(window, cell, 0))

	def EnableMultiPage(self):
		self.prevButton.Show()
		self.nextButton.Show()

	def EnableSinglePage(self):
		self.prevButton.Hide()
		self.nextButton.Hide()

	def SetInvItemSlot(self, window_type, cell):
		self.invItemPos = (window_type, cell)
		if window_type != 0:
			itemVnum = player.GetItemIndex(window_type, cell)
			itemCount = player.GetItemCount(window_type, cell)
			if itemVnum == 89019:
				itemCount = player.GetItemMetinSocket(window_type, cell, 0)
			self.openItemSlot.SetItemSlot(0, itemVnum, itemCount)
			self.SlotBG.Show()
			self.openItemSlot.Show()
			self.openButton1.Show()
			self.openButton2.Show()
			self.openButton3.Show()
			self.openButton4.Show()
			if itemVnum == 89019:
				self.openButton1.SetPosition(105, 38)
				self.openButton2.Hide()
				self.openButton3.Hide()
				self.openButton4.Hide()
			else:
				self.openButton1.SetPosition(75, 30)
		else:
			self.openItemSlot.SetItemSlot(0, 0, 0)
			self.SlotBG.Hide()
			self.openItemSlot.Hide()
			self.openButton1.Hide()
			self.openButton2.Hide()
			self.openButton3.Hide()
			self.openButton4.Hide()

	def RefreshItems(self, chestVnum):
		if chestVnum:
			self.currentChest = chestVnum
		if self.currentChest not in self.chestDrop:
			return
		if self.currentChest == 89019:
			self.__ArrangeRazador()
		if 2 in self.chestDrop[self.currentChest]:
			self.EnableMultiPage()
		else:
			self.EnableSinglePage()
		self.RefreshItemSlot()

	def __ArrangeRazador(self):
		entries = [value for page in self.chestDrop[89019].values() for value in page.values()]
		pages = {1: {}, 2: {}, 3: {}}
		weapons, armor, accessories, rewards = [], [], [], []
		for value in entries:
			vnum = value[0]
			if vnum < 3:
				pages[3][len(pages[3])] = value
			elif vnum in (11290, 11490, 11690, 11890):
				armor.append(value)
			elif vnum in (13140, 14200, 16200, 17200, 18080):
				accessories.append(value)
			elif vnum < 10000:
				weapons.append(value)
			else:
				rewards.append(value)
		for start, group in ((0, weapons), (30, armor), (34, accessories)):
			for index, value in enumerate(sorted(group)):
				pages[1][start + index] = value
		for index, value in enumerate(sorted(rewards)):
			pages[2][index] = value
		self.chestDrop[89019] = pages

	def RefreshItemSlot(self):
		self.pageTitle.Hide()
		for line in self.currencyLines:
			line.Hide()
		self.wndItem.Show()
		if self.currentChest == 89019:
			titles = (localeInfo.RAZADOR_EQUIPMENT, localeInfo.RAZADOR_REWARDS, localeInfo.RAZADOR_CURRENCY)
			self.pageTitle.SetText("%s  %d/3" % (titles[self.currentPage - 1], self.currentPage))
			self.pageTitle.Show()
			if self.currentPage == 3:
				self.wndItem.Hide()
				for line, (kind, units) in zip(self.currencyLines, sorted(self.chestDrop[89019][3].values())):
					label = localeInfo.RAZADOR_GOLD if kind == 1 else localeInfo.RAZADOR_EXP
					line.SetText(label % format(units * 100000, ",").replace(",", "."))
					line.Show()
				return
		for i in range(10 * 5):
			self.wndItem.ClearSlot(i)
		if self.currentChest in self.chestDrop and self.currentPage in self.chestDrop[self.currentChest]:
			for key, value in self.chestDrop[self.currentChest][self.currentPage].items():
				itemVnum, itemCount = value[0], value[1]
				if itemCount <= 1:
					itemCount = 0
				self.wndItem.SetItemSlot(key, itemVnum, itemCount)
		wndMgr.RefreshSlot(self.wndItem.GetWindowHandle())

	def OverInItem(self, slotIndex):
		if mouseModule.mouseController.isAttached():
			return
		if self.currentChest not in self.chestDrop:
			return
		if self.currentPage not in self.chestDrop[self.currentChest]:
			return
		if slotIndex not in self.chestDrop[self.currentChest][self.currentPage]:
			return
		if self.tooltipItem:
			itemVnum = self.chestDrop[self.currentChest][self.currentPage][slotIndex][0]
			self.tooltipItem.SetItemToolTip(itemVnum)
			self.tooltipItem.SetTop()
			self.tooltipItem.Show()

	def OverOutItem(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def OnPressEscapeKey(self):
		self.Close()
		return True
