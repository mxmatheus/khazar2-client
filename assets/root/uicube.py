import ui
import app
import net
import mouseModule
import player
import snd
import localeInfo
import item
import grp
import uiScriptLocale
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
		self.SetPosition(14, y)
		self.SetSize(232, 23)
		self.label = ui.TextLine()
		self.label.SetParent(self)
		self.label.AddFlag("not_pick")
		self.label.SetPosition(8, 4)
		self.label.Show()

	def ShowRecipe(self, text, active, heading, event):
		self.event = event
		self.SetColor(0xff59412b if active else 0xff35291e if heading else 0xff252321)
		self.label.SetPackedFontColor(0xffffd386 if heading else 0xffefebe4)
		self.label.SetText(text)
		self.Show()

	def OnMouseLeftButtonUp(self):
		self.event()


class CubeWindow(ui.ScriptWindow):

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.xShopStart = 0
		self.yShopStart = 0
		self.isUsable	= False

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/CubeWindow.py")
			
		except:
			import exception
			exception.Abort("CubeWindow.LoadDialog.LoadScript")

		try:
			GetObject=self.GetChild
			if app.IsRTL():
				self.board = GetObject("board")
				self.board.SetScale(-1.0, 1.0)
				self.board.SetRenderingRect(-1.0, 0.0, 1.0, 0.0)

			self.titleBar = GetObject("TitleBar")
			self.btnAccept = GetObject("AcceptButton")
			self.btnCancel = GetObject("CancelButton")
			self.cubeSlot = GetObject("CubeSlot")
			self.needMoney = GetObject("NeedMoney")
			self.contentScrollbar = GetObject("contentScrollbar")
			self.resultSlots = [GetObject("result1"), GetObject("result2"), GetObject("result3")]
			self.materialSlots = [ 
				[GetObject("material11"), GetObject("material12"), GetObject("material13"), GetObject("material14"), GetObject("material15")],
				[GetObject("material21"), GetObject("material22"), GetObject("material23"), GetObject("material24"), GetObject("material25")],
				[GetObject("material31"), GetObject("material32"), GetObject("material33"), GetObject("material34"), GetObject("material35")],
			]


			row = 0
			for materialRow in self.materialSlots:
				j = 0
				for material in materialRow:
					material.SetOverInItemEvent(lambda trash = 0, rowIndex = row,  col = j: self.__OverInMaterialSlot(trash, rowIndex, col))
					material.SetSelectItemSlotEvent(lambda trash = 0, rowIndex = row,  col = j: self.__OnSelectMaterialSlot(trash, rowIndex, col))
					material.SetOverOutItemEvent(lambda : self.__OverOutMaterialSlot())
					j = j + 1
				row = row + 1

			row = 0
			for resultSlot in self.resultSlots:
				resultSlot.SetOverInItemEvent(lambda trash = 0, rowIndex = row: self.__OverInCubeResultSlot(trash, rowIndex))
				resultSlot.SetOverOutItemEvent(lambda : self.__OverOutMaterialSlot())
				row = row + 1



		except:
			import exception
			exception.Abort("CubeWindow.LoadDialog.BindObject")

		self.contentScrollbar.SetScrollStep(0.15)
		self.contentScrollbar.SetScrollEvent(ui.__mem_func__(self.OnScrollResultList))
		self.cubeSlot.SetSelectEmptySlotEvent(ui.__mem_func__(self.__OnSelectEmptySlot))
		self.cubeSlot.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnSelectItemSlot))
		self.cubeSlot.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInItem))
		self.cubeSlot.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutItem))
		
		self.titleBar.SetCloseEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.btnCancel.SetEvent(ui.__mem_func__(self.__OnCloseButtonClick))
		self.btnAccept.SetEvent(ui.__mem_func__(self.__OnAcceptButtonClick))

		self.cubeItemInfo = {}
		self.cubeResultInfos = []
		self.cubeMaterialInfos = {}

		self.tooltipItem = None

		self.firstSlotIndex = 0
		self.RESULT_SLOT_COUNT = 1
		self.rows = [RecipeRow(self, 38 + index * 24) for index in range(10)]
		self.contentScrollbar.SetScrollBarSize(240)
		self.GetChild("result1board").SetPosition(25, 279)
		self.GetChild("result2board").Hide()
		self.GetChild("result3board").Hide()
		self.categories = set()
		self.recipeRows = []
		self.recipeGold = {}
		self.selected = None
		self.npcVnum = 0
		self.SLOT_SIZEX	= 32
		self.SLOT_SIZEY	= 32
		self.CUBE_SLOT_COUNTX = 8
		self.CUBE_SLOT_COUNTY = 3

	def SetItemToolTip(self, itemTooltip):
		self.tooltipItem = itemTooltip

	def GetResultCount(self):
		return len(self.cubeResultInfos)

	def OnScrollResultList(self):
		self.__RefreshRecipes()

	def OnRunMouseWheel(self, delta):
		if delta > 0:
			self.contentScrollbar.OnUp()
		else:
			self.contentScrollbar.OnDown()
		return True

	def AddCubeResultItem(self, itemVnum, count):
		self.cubeResultInfos.append((itemVnum, count))
		self.__BuildRecipes()
		#self.Refresh()

	def SetRecipeGold(self, index, gold):
		self.recipeGold[index] = gold

	def __BuildRecipes(self):
		groups = [[], [], []]
		for index, (vnum, count) in enumerate(self.cubeResultInfos):
			item.SelectItem(vnum)
			kind = item.GetItemType()
			group = 0 if kind == item.ITEM_TYPE_WEAPON else 1 if kind == item.ITEM_TYPE_METIN else 2
			groups[group].append(index)
		self.recipeRows = []
		for group, indices in enumerate(groups):
			if indices:
				self.recipeRows.append((group, None))
				if group in self.categories:
					self.recipeRows.extend((group, index) for index in indices)

	def __ToggleCategory(self, group):
		if group in self.categories:
			self.categories.remove(group)
		else:
			self.categories.add(group)
		self.__BuildRecipes()
		self.contentScrollbar.SetPos(0)
		self.Refresh()

	def __SelectRecipe(self, index):
		if index != self.selected:
			for slot in list(self.cubeItemInfo):
				net.SendChatPacket("/cube del %d" % slot)
			self.cubeItemInfo.clear()
			self.selected = index
			self.firstSlotIndex = index
			self.Refresh()
		if self.npcVnum == 20990:
			self.__OnSelectMaterialSlot(0, 0, 0)

	def __RefreshRecipes(self):
		labels = (localeInfo.CUBE_WEAPONS, localeInfo.CUBE_STONES, localeInfo.CUBE_OTHER)
		overflow = max(0, len(self.recipeRows) - len(self.rows))
		if overflow:
			self.contentScrollbar.Show()
		else:
			self.contentScrollbar.Hide()
		start = int(overflow * self.contentScrollbar.GetPos() + 0.5)
		for offset, row in enumerate(self.rows):
			if start + offset >= len(self.recipeRows):
				row.Hide()
				continue
			group, index = self.recipeRows[start + offset]
			if index is None:
				text = ("- " if group in self.categories else "+ ") + labels[group]
				row.ShowRecipe(text, False, True, lambda g=group: self.__ToggleCategory(g))
			else:
				item.SelectItem(self.cubeResultInfos[index][0])
				text = "    " + item.GetItemName()
				if self.npcVnum == 20990:
					text += " (100%)"
				row.ShowRecipe(text, index == self.selected, False, lambda i=index: self.__SelectRecipe(i))

	def AddMaterialInfo(self, itemIndex, orderIndex, itemVnum, itemCount):
		if itemIndex not in self.cubeMaterialInfos:
			self.cubeMaterialInfos[itemIndex] = [[], [], [], [], []]

		self.cubeMaterialInfos[itemIndex][orderIndex].append((itemVnum, itemCount))
		#print "AddMaterialInfo", itemIndex, orderIndex, itemVnum, itemCount, self.cubeMaterialInfos

	def ClearCubeResultItem(self):
		self.cubeResultInfos = []
		self.recipeRows = []
		self.selected = None
		self.Refresh()

	def Destroy(self):
		self.ClearDictionary()
		
		self.titleBar = None
		self.btnAccept = None
		self.btnCancel = None
		self.cubeSlot = None
		self.tooltipItem = None
		self.needMoney = None
		self.rows = []

	def __OverOutMaterialSlot(self):
		self.tooltipItem.SetCannotUseItemForceSetDisableColor(True)
		self.tooltipItem.HideToolTip()

	def __OverInCubeResultSlot(self, trash, resultIndex):
		self.tooltipItem.ClearToolTip()
		self.tooltipItem.SetCannotUseItemForceSetDisableColor(True)

		metinSlot = []
		for i in range(player.METIN_SOCKET_MAX_NUM):
			metinSlot.append(0)
		attrSlot = []
		for i in range(player.ATTRIBUTE_SLOT_MAX_NUM):
			attrSlot.append((0, 0))

		#print "resultIndex, firstSlotIndex", resultIndex, self.firstSlotIndex

		resultIndex = resultIndex + self.firstSlotIndex
		itemVnum, itemCount = self.cubeResultInfos[resultIndex]

		self.tooltipItem.AddItemData(itemVnum, metinSlot, attrSlot)
		

	# Click material to find and register item from inventory.
	def __OnSelectMaterialSlot(self, trash, resultIndex, materialIndex):
		resultIndex = resultIndex + self.firstSlotIndex
		if resultIndex not in self.cubeMaterialInfos:
			return

		materialInfo = self.cubeMaterialInfos[resultIndex]
		materialCount = len(materialInfo[materialIndex])

		if 0 == materialCount:
			return

		for itemVnum, itemCount in materialInfo[materialIndex]:
			remaining = itemCount
			for pos, cell in self.cubeItemInfo.items():
				if player.GetItemIndex(cell) == itemVnum:
					remaining -= player.GetItemCount(cell)
			if remaining <= 0:
				return
			cells = []
			for cell in self.__InventoryCells():
				if cell not in self.cubeItemInfo.values() and player.GetItemIndex(cell) == itemVnum:
					cells.append(cell)
					remaining -= player.GetItemCount(cell)
					if remaining <= 0:
						break
			if remaining > 0:
				continue
			occupied = set()
			for pos, cell in self.cubeItemInfo.items():
				item.SelectItem(player.GetItemIndex(cell))
				occupied.update(pos + y * self.CUBE_SLOT_COUNTX for y in range(item.GetItemSize()[1]))
			item.SelectItem(itemVnum)
			height = item.GetItemSize()[1]
			placements = []
			for cell in cells:
				for pos in range(self.CUBE_SLOT_COUNTX * (self.CUBE_SLOT_COUNTY - height + 1)):
					area = {pos + y * self.CUBE_SLOT_COUNTX for y in range(height)}
					if not area.intersection(occupied):
						occupied.update(area)
						placements.append((pos, cell))
						break
				else:
					return
			for pos, cell in placements:
				self.cubeItemInfo[pos] = cell
				net.SendChatPacket("/cube add %d %d" % (pos, cell))
			self.Refresh()
			return

	def __InventoryCells(self):
		yield from range(player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT)
		for kind in ("UPGRADE_ITEMS", "STONE"):
			start = getattr(item, kind + "_INVENTORY_SLOT_START", None)
			if start is not None:
				yield from range(start, start + getattr(player, kind + "_INVENTORY_SLOT_COUNT"))

	def __OverInMaterialSlot(self, trash, resultIndex, col):
		self.tooltipItem.ClearToolTip()
		self.tooltipItem.SetCannotUseItemForceSetDisableColor(False)

		resultIndex = resultIndex + self.firstSlotIndex

		if resultIndex not in self.cubeMaterialInfos:
			return

		i = 0
		materialInfo = self.cubeMaterialInfos[resultIndex]
		materialCount = len(materialInfo[col])

		for itemVnum, count in materialInfo[col]:
			item.SelectItem(itemVnum)
			if sum(player.GetItemCount(cell) for cell in self.__InventoryCells() if player.GetItemIndex(cell) == itemVnum) >= count:
				self.tooltipItem.AppendTextLine("%s" % (item.GetItemName()), grp.GenerateColor(0.5411, 0.7254, 0.5568, 1.0)).SetFeather()
			else:
				self.tooltipItem.AppendTextLine("%s" % (item.GetItemName()), grp.GenerateColor(0.9, 0.4745, 0.4627, 1.0)).SetFeather()
			
			if i < materialCount - 1:
				self.tooltipItem.AppendTextLine(uiScriptLocale.CUBE_REQUIRE_MATERIAL_OR)
				
			i = i + 1

		self.tooltipItem.Show()
	

	def Open(self):
		self.cubeItemInfo = {}
		self.cubeResultInfos = []
		self.cubeMaterialInfos = {}
		self.recipeGold = {}
		self.selected = None
		self.categories = set()
		self.recipeRows = []
		self.contentScrollbar.SetPos(0)
		self.Refresh()
		self.Show()

		self.isUsable	= True
		(self.xShopStart, self.yShopStart, z) = player.GetMainCharacterPosition()

	def UpdateInfo(self, gold, itemVnum, count):
		if self.needMoney and self.selected is not None:
			self.needMoney.SetText(localeInfo.NumberToMoneyString(self.recipeGold.get(self.selected, gold)))

		self.Refresh()

	def OnPressEscapeKey(self):
		self.__OnCloseButtonClick()
		return True
	
	def Close(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

		self.Hide()
		self.cubeItemInfo = {}
		self.cubeMaterialInfos = {}
		self.cubeResultInfos = []
		self.firstSlotIndex = 0
		self.contentScrollbar.SetPos(0)

		if self.needMoney:
			self.needMoney.SetText("0")		

	def Clear(self):
		self.Refresh()

	def Refresh(self):
		self.__RefreshRecipes()
		for slotPos in range(self.cubeSlot.GetSlotCount()):

			if not slotPos in self.cubeItemInfo:
				self.cubeSlot.ClearSlot(slotPos)
				continue

			invenPos = self.cubeItemInfo[slotPos]
			itemCount = player.GetItemCount(invenPos)
			if itemCount > 0:
				self.cubeSlot.SetItemSlot(slotPos, player.GetItemIndex(invenPos), itemCount)
			else:
				del self.cubeItemInfo[slotPos]
				self.cubeSlot.ClearSlot(slotPos)

		self.cubeSlot.RefreshSlot()
		self.resultSlots[0].ClearSlot(0)
		for slot in self.materialSlots[0]:
			slot.ClearSlot(0)
		if self.selected is None:
			self.GetChild("result1board").Hide()
			self.needMoney.SetText("0")
			return
		self.GetChild("result1board").Show()
		self.needMoney.SetText(localeInfo.NumberToMoneyString(self.recipeGold.get(self.selected, 0)))
		i = 0
		for itemVnum, count in self.cubeResultInfos[self.firstSlotIndex:self.firstSlotIndex + 1]:
			currentSlot = self.resultSlots[i]

			item.SelectItem(itemVnum)
			
			currentSlot.SetItemSlot(0, itemVnum, count)
			currentSlot.Show()

			# Center Align
			item.SelectItem(itemVnum)
			sizeX, sizeY = item.GetItemSize()
			localX, localY = currentSlot.GetLocalPosition()

			currentSlot.SetSize(self.SLOT_SIZEX, self.SLOT_SIZEY * sizeY)

			adjustLocalY = 0
			if sizeY < 3:
				adjustLocalY = int(32 / sizeY)

			currentSlot.SetPosition(localX, 0 + adjustLocalY)

			i = i + 1
			if self.RESULT_SLOT_COUNT <= i:
				break

		#print "self.cubeMaterialInfos : ", self.cubeMaterialInfos
		if self.firstSlotIndex in self.cubeMaterialInfos:
			for i in range(self.RESULT_SLOT_COUNT):
				materialList = self.cubeMaterialInfos[self.firstSlotIndex + i]
				#print "Refresh ::: ", materialList
				j = 0
				for materialInfo in materialList:
					if 0 < len(materialInfo):
						currentSlot = self.materialSlots[i][j]
						itemVnum, itemCount = materialInfo[0]
						currentSlot.SetItemSlot(0, itemVnum, itemCount)
						j = j + 1

						# Center Align
						item.SelectItem(itemVnum)
						sizeX, sizeY = item.GetItemSize()
						localX, localY = currentSlot.GetLocalPosition()

						currentSlot.SetSize(self.SLOT_SIZEX, self.SLOT_SIZEY * sizeY)

						adjustLocalY = 0
						if sizeY < 3:
							adjustLocalY = int(32 / sizeY)

						currentSlot.SetPosition(localX, 0 + adjustLocalY)

				for k in range(5):
					if k >= j:
						self.materialSlots[i][k].ClearSlot(0)

				if self.RESULT_SLOT_COUNT <= i:
					break

		self.cubeSlot.RefreshSlot()

	def __OnCloseButtonClick(self):
		if self.isUsable:
			self.isUsable = False

			print("Close cube")
			net.SendChatPacket("/cube close")

		self.Close()

	def __OnAcceptButtonClick(self):
		if not self.cubeItemInfo or self.selected is None:
			return
		
		print("Start cube crafting")		
		#for invenPos in self.cubeItemInfo.values():
		#	net.SendChatPacket("/cube add " + str(invenPos))
		net.SendChatPacket("/cube make")			
		
	def __OnSelectEmptySlot(self, selectedSlotPos):

		isAttached = mouseModule.mouseController.isAttached()
		if isAttached:
			attachedSlotType = mouseModule.mouseController.GetAttachedType()
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			mouseModule.mouseController.DeattachObject()

			if attachedSlotType not in (player.SLOT_TYPE_INVENTORY, getattr(player, "SLOT_TYPE_STONE_INVENTORY", -1),
					getattr(player, "SLOT_TYPE_UPGRADE_ITEMS_INVENTORY", -1)):
				return

			for slotPos, invenPos in list(self.cubeItemInfo.items()):
				if invenPos == attachedSlotPos:
					del self.cubeItemInfo[slotPos]
			
			if self.selected is not None and self.npcVnum == 20990:
				materials = self.cubeMaterialInfos.get(self.selected, [])
				if not any(v == player.GetItemIndex(attachedSlotPos) for group in materials for v, count in group):
					return
			self.cubeItemInfo[selectedSlotPos] = attachedSlotPos
			net.SendChatPacket("/cube add %d %d" % (selectedSlotPos, attachedSlotPos))

			self.Refresh()

	def __OnSelectItemSlot(self, selectedSlotPos):

		isAttached = mouseModule.mouseController.isAttached()
		if isAttached:
			snd.PlaySound("sound/ui/loginfail.wav")
			mouseModule.mouseController.DeattachObject()

		else:
			if not selectedSlotPos in self.cubeItemInfo:
				return

			snd.PlaySound("sound/ui/drop.wav")

			net.SendChatPacket("/cube del %d " % selectedSlotPos)
			del self.cubeItemInfo[selectedSlotPos]

			self.Refresh()

	def __OnOverInItem(self, slotIndex):
		if self.tooltipItem:
			if slotIndex in self.cubeItemInfo:
				self.tooltipItem.SetInventoryItem(self.cubeItemInfo[slotIndex])

	def __OnOverOutItem(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def OnUpdate(self):
		USE_SHOP_LIMIT_RANGE = 1000

		(x, y, z) = player.GetMainCharacterPosition()
		if abs(x - self.xShopStart) > USE_SHOP_LIMIT_RANGE or abs(y - self.yShopStart) > USE_SHOP_LIMIT_RANGE:
			self.__OnCloseButtonClick()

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
