#author: dracaryS

import wndMgr
import constInfo
import localeInfo
import ui
import player
import item
import net
import app
import chat

IMG_DIR = "whell_of_fortune/"

#INFO_MODE = 0

whellConfig = {
	0 : {
		"design_directory" : "design_0",
		"spin_name" : "Cevir# Cark Anahtari Premium",
		"title" : "Kader Carki",
		"name" : "Anahtar",
		"item" : 900009,
		"reward" : [],
	},
	49 : {
		"design_directory" : "design_1",
		"spin_name" : "Cevir",
		"title" : "Bronz Cark Odulleri",
		"name" : "Bronz Çark",
		"item" : 900013,
		"reward" : [],
	},
	19 : {
		"design_directory" : "design_2",
		"spin_name" : "Cevir",
		"title" : "Gumus Cark Odulleri",
		"name" : "Gümüş Çark",
		"item" : 900011,
		"reward" : [],
	},
	29 : {
		"design_directory" : "design_3",
		"spin_name" : "Cevir",
		"title" : "Altin Cark Odulleri",
		"name" : "Altın Çark",
		"item" : 900012,
		"reward" : [],
	},
	39 : {
		"design_directory" : "design_4",
		"spin_name" : "Cevir",
		"title" : "Zumrut Cark Odulleri",
		"name" : "Zümrüt Çark",
		"item" : 900010,
		"reward" : [],
	},
}

class WheelofFortune(ui.BoardWithTitleBar):
	def __init__(self):
		ui.BoardWithTitleBar.__init__(self)
		self.__LoadGame()

	def Destroy(self):
		self.__children = {}
		self.Hide()

	def __LoadGame(self):
		self.Destroy()

		self.AddFlag("movable")
		self.AddFlag("attach")
		self.AddFlag("float")
		self.SetTitleName(localeInfo.WHEEL_GAME_TITLE)
		self.SetCloseEvent(self.Close)
		self.SetSize(449, 700)

		NEW_IMG_DIR = IMG_DIR + whellConfig[0]["design_directory"] + "/"

		board = CreateWindow(ui.ImageBox(), self, (5, 28), NEW_IMG_DIR+"wallpaper.tga")
		board.AddFlag("attach")
		self.__children["board"] = board

		infoBtn = CreateWindow(ui.Button(), board, (402, 5))
		infoBtn.SetUpVisual(NEW_IMG_DIR+"info_0.tga")
		infoBtn.SetOverVisual(NEW_IMG_DIR+"info_1.tga")
		infoBtn.SetDownVisual(NEW_IMG_DIR+"info_2.tga")
		self.__children["infoBtn"] = infoBtn

		fortuneImg = CreateWindow(ui.ImageBox(), board, (28, 23), NEW_IMG_DIR+"fortune.tga")
		fortuneImg.AddFlag("not_pick")
		self.__children["fortuneImg"] = fortuneImg

		fortuneSingle = CreateWindow(ui.ExpandedImageBox(), board, (164, 38), NEW_IMG_DIR+"single.tga")
		fortuneSingle.AddFlag("not_pick")
		self.__children["fortuneSingle"] = fortuneSingle

		wheelCircle = CreateWindow(ui.ExpandedImageBox(), board, (155, 136), NEW_IMG_DIR+"circle.tga")
		wheelCircle.AddFlag("not_pick")
		self.__children["wheelCircle"] = wheelCircle

		wheelBtn = CreateWindow(ui.Button(), board, (160, 155))
		wheelBtn.SetUpVisual(NEW_IMG_DIR+"wheel_0.tga")
		wheelBtn.SetOverVisual(NEW_IMG_DIR+"wheel_1.tga")
		wheelBtn.SetDownVisual(NEW_IMG_DIR+"wheel_2.tga")
		wheelBtn.SetEvent(ui.__mem_func__(self.__StartWheel))
		self.__children["wheelBtn"] = wheelBtn

		wheelBtnText = CreateWindow(ui.MultiTextLine(), wheelBtn, (wheelBtn.GetWidth() // 2, wheelBtn.GetHeight() // 2))
		wheelBtnText.AddFlag("not_pick")
		wheelBtnText.SetTextType("horizontal#center")
		wheelBtnText.SetOutline(True)
		wheelBtnText.SetText("Spin#1x Cark Anahtari Premium")
		self.__children["wheelBtnText"] = wheelBtnText

		wheelBtnItem = CreateWindow(ui.ImageBox(), wheelBtn, (wheelBtn.GetWidth() // 2 - 16, wheelBtn.GetHeight() // 2 - 30), "icon/item/pass.png")
		wheelBtnItem.AddFlag("not_pick")
		self.__children["wheelBtnItem"] = wheelBtnItem

		#if INFO_MODE:
		#	self.__children["debugText"] = CreateWindow(ui.MultiTextLine(), board, (180, 140+wheelCircle.GetHeight()))

		event = lambda index = 0 : ui.__mem_func__(self.SetAnimationStatus)(index)
		self.__children["animationCheckBox"] = ui.CheckBoxNew(board, 10, 10, event)

		animationText = CreateWindow(ui.TextLine(), board, (20+self.__children["animationCheckBox"].GetWidth(), 10), localeInfo.WHEEL_GAME_SKIP_ANIMATION)
		animationText.SetOutline()
		self.__children["animationText"] = animationText

		titleBg = CreateWindow(ui.ImageBox(), self, ((self.GetWidth() // 2) - 197, 28 + board.GetHeight() + 10), NEW_IMG_DIR + "title_bg.tga")
		titleBg.AddFlag("not_pick")
		self.__children["titleBg"] = titleBg

		titleText = CreateWindow(ui.TextLine(), titleBg, (0, 0), "hello")
		titleText.SetWindowHorizontalAlignCenter()
		titleText.SetWindowVerticalAlignCenter()
		titleText.SetVerticalAlignCenter()
		titleText.SetHorizontalAlignCenter()
		self.__children["titleText"] = titleText

		dragonCoinRefresh = CreateWindow(ui.Button(), board, (288 + 60, 360))
		dragonCoinRefresh.SetUpVisual(IMG_DIR+"refresh_btn_0.tga")
		dragonCoinRefresh.SetOverVisual(IMG_DIR+"refresh_btn_1.tga")
		dragonCoinRefresh.SetDownVisual(IMG_DIR+"refresh_btn_2.tga")
		dragonCoinRefresh.SetEvent(ui.__mem_func__(self.__RefreshDragonCoin))
		dragonCoinRefresh.SetToolTipText("Refresh Dragon Coin")
		dragonCoinRefresh.Hide()
		self.__children["dragonCoinRefresh"] = dragonCoinRefresh


		dragonCoinSlot = CreateWindow(ui.ImageBox(), board, (288, 385), NEW_IMG_DIR + "dc_slot.tga")
		dragonCoinSlot.AddFlag("not_pick")
		# dragonCoinSlot.Hide()
		self.__children["dragonCoinSlot"] = dragonCoinSlot
		self.__children["dragonCoinSlot"].Hide()

		dragonCoinText = CreateWindow(ui.TextLine(), dragonCoinSlot, (0, 0), "Dragon Coin: 0")
		dragonCoinText.SetWindowHorizontalAlignCenter()
		dragonCoinText.SetWindowVerticalAlignCenter()
		dragonCoinText.SetVerticalAlignCenter()
		dragonCoinText.SetHorizontalAlignCenter()
		dragonCoinText.Hide()
		self.__children["dragonCoinText"] = dragonCoinText

		wndItem = ui.GridSlotWindow()
		wndItem.SetParent(self)
		wndItem.SetPosition(32, 28 + board.GetHeight() + 10 + titleBg.GetHeight() + 15)
		wndItem.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
		wndItem.SetOverInItemEvent(ui.__mem_func__(self.__OverIn))
		wndItem.SetOverOutItemEvent(ui.__mem_func__(self.__OverIn))
		wndItem.ArrangeSlot(0, 12, 6, 32, 32, 0, 0)
		wndItem.RefreshSlot()
		wndItem.SetSlotBaseImage("images/inventory/slot.tga", 1.0, 1.0, 1.0, 1.0)
		wndItem.Show()
		wndItem.itemDataDict = {}
		self.__children["wndItem"] = wndItem


		specialItemInfo = CreateWindow(ui.TextLine(), board, (board.GetWidth() - 13, board.GetHeight() - 60), "Unknown", "horizontal:right")
		specialItemInfo.SetOutline()
		self.__children["specialItemInfo"] = specialItemInfo

		wndItemSpecial = ui.GridSlotWindow()
		wndItemSpecial.SetParent(board)
		wndItemSpecial.SetPosition(board.GetWidth() - 45, board.GetHeight() - 45)
		wndItemSpecial.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
		wndItemSpecial.SetOverInItemEvent(ui.__mem_func__(self.__OverInSpecial))
		wndItemSpecial.SetOverOutItemEvent(ui.__mem_func__(self.__OverInSpecial))
		wndItemSpecial.ArrangeSlot(0, 1, 1, 32, 32, 0, 0)
		wndItemSpecial.RefreshSlot()
		wndItemSpecial.SetSlotBaseImage("images/inventory/slot.tga", 1.0, 1.0, 1.0, 1.0)
		wndItemSpecial.Show()
		self.__children["wndItemSpecial"] = wndItemSpecial

		itemPositions = [(205, 65), (275, 90), (320, 160), (320, 235), (275, 290), (205, 320), (130, 295), (90, 235), (85, 160), (130, 90)]
		for position in itemPositions:
			self.__children["wheelItem"+str(itemPositions.index(position))] = CreateWindow(ItemTrailer(), board, position, "", "", (32, 32))

		self.__children["circleRotation"] = 0
		self.__children["showAnimation"] = True
		self.__children["giftIndex"] = 0
		self.__children["wheelStep"] = -1

		for key, data in whellConfig.items():
			whellConfig[key]["reward"] = []

		self.__PrepareDesign(0)

	def __ClickEvent(self, *unusedArgs):
		gamePresent = self.__children["gamePresent"] if "gamePresent" in self.__children else None
		if not gamePresent:
			gamePresent = CreateWindow(ui.ThinBoardGold(), None, (0, 0))
			gamePresent.AddFlag("float")
			self.__children["gamePresent"] = gamePresent
			global whellConfig
			y = 10
			windowWidth = 0
			for key in (49, 19, 29, 39):
				data = whellConfig[key]
				btn = CreateWindow(ui.Button(), gamePresent, (10, y))
				btn.SetUpVisual("whell_of_fortune/small_btn_00.png")
				btn.SetOverVisual("whell_of_fortune/small_btn_01.png")
				btn.SetDownVisual("whell_of_fortune/small_btn_02.png")
				btn.SAFE_SetEvent(self.__OpenDesign, key)
				btn.SetText(data["name"])
				btn.SetToolTipText(data["name"])
				self.__children["gameBtn"+str(key)] = btn
				y += btn.GetHeight() + 7
				windowWidth = 10 + btn.GetWidth() + 10
			gamePresent.SetSize(windowWidth, y)
			icon = self.__children["gameIcon"]
			(x, y) = icon.GetGlobalPosition()
			gamePresent.SetPosition(x, y + icon.GetHeight() + 5)
			gamePresent.SetTop()
			return
		if gamePresent.IsShow():
			gamePresent.Hide()
		else:
			gamePresent.Show()
			gamePresent.SetTop()


	def __OpenDesign(self, design):
		self.__children["gamePresent"].Hide()
		self.Open(int(design))

	def SetStatus(self, status):
		gameIcon = self.__children["gameIcon"] if "gameIcon" in self.__children else None
		gamePresent = self.__children["gamePresent"] if "gamePresent" in self.__children else None
		if status:
			if not gameIcon:
				gameIcon = CreateWindow(ui.Button(), None, (wndMgr.GetScreenWidth()-250, 20))
				gameIcon.SetUpVisual("ibrahimgokalp/animation/wheel4.png")
				gameIcon.SetOverVisual("ibrahimgokalp/animation/wheel4.png")
				gameIcon.SetDownVisual("ibrahimgokalp/animation/wheel4.png")
				gameIcon.AddFlag("float")
				gameIcon.SetEvent(ui.__mem_func__(self.__ClickEvent))
				self.__children["gameIcon"] = gameIcon
			gameIcon.Show()
			gameIcon.SetTop()
		else:
			if gamePresent:
				gamePresent.Hide()
			if gameIcon:
				gameIcon.Hide()

	def __PrepareDesign(self, index):
		self.__children["currentDesign"] = index
		
		global whellConfig
		whellData = whellConfig[index]

		NEW_IMG_DIR = IMG_DIR + whellConfig[index]["design_directory"] + "/"

		infoBtn = self.__children["infoBtn"]
		infoBtn.SetUpVisual(NEW_IMG_DIR+"info_0.tga")
		infoBtn.SetOverVisual(NEW_IMG_DIR+"info_1.tga")
		infoBtn.SetDownVisual(NEW_IMG_DIR+"info_2.tga")

		self.__children["board"].LoadImage(NEW_IMG_DIR+"wallpaper.tga")

		self.__children["fortuneImg"].LoadImage(NEW_IMG_DIR+"fortune.tga")
		self.__children["fortuneSingle"].LoadImage(NEW_IMG_DIR+"single.tga")
		self.__children["wheelCircle"].LoadImage(NEW_IMG_DIR+"circle.tga")
		self.__children["titleBg"].LoadImage(NEW_IMG_DIR+"title_bg.tga")

		wheelBtn = self.__children["wheelBtn"]
		wheelBtn.SetUpVisual(NEW_IMG_DIR+"wheel_0.tga")
		wheelBtn.SetOverVisual(NEW_IMG_DIR+"wheel_1.tga")
		wheelBtn.SetDownVisual(NEW_IMG_DIR+"wheel_2.tga")

		self.__children["dragonCoinSlot"].LoadImage(NEW_IMG_DIR + "dc_slot.tga")


		if index == 0:
			self.__children["dragonCoinRefresh"].Hide()
			self.__children["dragonCoinSlot"].Hide()
			self.__children["wheelBtnItem"].Hide()
			
			self.__children["specialItemInfo"].Hide()
			self.__children["wndItemSpecial"].Hide()

			if "dcPacket" not in self.__children:
				self.__children["dcPacket"] = True
				self.__RefreshDragonCoin()

		else:
			self.__children["dragonCoinRefresh"].Hide()
			self.__children["dragonCoinSlot"].Hide()

			item.SelectItem(whellData["item"])
			self.__children["wheelBtnItem"].LoadImage(item.GetIconImageFileName())
			self.__children["wheelBtnItem"].Show()

			self.__children["wndItemSpecial"].Show()
			self.__children["specialItemInfo"].Show()

		rewardData = whellData["reward"]

		if not len(rewardData) and (self.__children["loadItem" + str(index)] if ("loadItem" + str(index)) in self.__children else False) == False:
			self.__children["loadItem" + str(index)] = True
			net.SendChatPacket("/whell loaditem "+str(index))

		itemDataDict = {}
		wndItem = self.__children["wndItem"]
		for j in range(12 * 6):
			wndItem.ClearSlot(j)

		grid = Grid(12, 6)
		for itemData in rewardData:
			item.SelectItem(itemData[0])
			pos = grid.find_blank(*item.GetItemSize())
			if not len(item.GetItemName()) or pos == -1:
				continue
			grid.put(pos, *item.GetItemSize())
			itemDataDict[pos] = itemData[0]
			wndItem.SetItemSlot(pos, itemData[0], 0 if itemData[1] == 1 else itemData[1])
		wndItem.itemDataDict = itemDataDict
		wndItem.RefreshSlot()

		for j in range(10):
			itemTrailer = self.__children["wheelItem"+str(j)]
			itemTrailer.Clear()
			if len(rewardData):
				for x in range(10):
					itemTrailer.LoadItem(*rewardData[app.GetRandom(0, len(rewardData)-1)])
		
		self.__children["circleRotation"] = 0
		self.__children["giftIndex"] = 0
		self.__children["wheelStep"] = -1
		self.__children["wheelCircle"].SetRotation(self.__children["circleRotation"])
		self.__UpdateSingleFortune()

		self.__children["wheelBtnText"].SetText(whellData["spin_name"])
		self.__children["titleText"].SetText(whellData["title"])

	def __OverInSpecial(self, index = -1):
		interface = constInfo.GetInterfaceInstance()
		if not interface:
			return
		if index >= 0:
			global whellConfig
			interface.tooltipItem.SetItemToolTip(whellConfig[self.__children["currentDesign"]]["item"])
		else:
			interface.tooltipItem.HideToolTip()

	def __OverIn(self, index = -1):
		interface = constInfo.GetInterfaceInstance()
		if not interface:
			return
		if index >= 0:
			global whellConfig
			interface.tooltipItem.SetItemToolTip(self.__children["wndItem"].itemDataDict[index])
		else:
			interface.tooltipItem.HideToolTip()

	def SetLoadWhellData(self, designIdx, itemData):
		global whellConfig
		splitData = itemData.split("#")
		for splitText in splitData:
			splitItem = splitText.split("|")
			if len(splitItem) == 2:
				whellConfig[designIdx]["reward"].append([int(splitItem[0]), int(splitItem[1])])

		if designIdx == self.__children["currentDesign"]:
			self.__PrepareDesign(designIdx)

	def SetWhellDragonCoin(self, val):
		self.__children["dragonCoinText"].SetText("Ejder Parasi: "+str(val))

	def __RefreshDragonCoin(self):
		net.SendChatPacket("/whell dcupdate")

	def SetAnimationStatus(self, key):
		animationCheckBox = self.__children["animationCheckBox"] if "animationCheckBox" in self.__children else None
		value = 1 if not animationCheckBox.GetCheck() else 0
		animationCheckBox.SetCheck(value)
		self.__children["showAnimation"] = False if value == 1 else True

	def GetRewardRotation(self, giftIndex):
		if giftIndex == 0:
			return 341+app.GetRandom(4, 18) if app.GetRandom(0, 1) == 0 else app.GetRandom(4, 19)
		else:
			return [0, 20, 58, 94, 126, 160, 196, 232, 268, 304, 341][giftIndex]+app.GetRandom(4,28)

	def __CloseMessageWindow(self):
		message_window = self.__children["message_window"] if "message_window" in self.__children else None
		if message_window:
			message_window.Destroy()
			del self.__children["message_window"]

	def ShowWhellReward(self, itemVnum, itemCount):
		self.__CloseMessageWindow()
		self.__children["message_window"] = MessageWindow(itemVnum, itemCount)

	def GetRotationToIndex(self, rotation):
		if rotation >= 341 and rotation <= 360 or rotation <= 20:
			return 0
		elif rotation >= 305 and rotation <= 305+38:
			return 9
		elif rotation >= 269 and rotation <= 269+38:
			return 8
		elif rotation >= 233 and rotation <= 233+38:
			return 7
		elif rotation >= 197 and rotation <= 197+38:
			return 6
		elif rotation >= 161 and rotation <= 161+38:
			return 5
		elif rotation >= 127 and rotation <= 127+38:
			return 4
		elif rotation >= 95 and rotation <= 95+38:
			return 3
		elif rotation >= 59 and rotation <= 59+38:
			return 2
		elif rotation >= 21 and rotation <= 21+38:
			return 1
		return 0

	def __SendServerDone(self):
		net.SendChatPacket("/whell done")

	def __Simulation(self):
		global whellConfig
		rewardData = whellConfig[self.__children["currentDesign"]]["reward"]
		if not len(rewardData):
			return

		itemList = []
		while True:
			itemData = rewardData[app.GetRandom(0, len(rewardData)-1)]
			if not itemData in itemList:
				itemList.append(itemData)
			if len(itemList) == 10:
				break
		text = ""
		for itemData in itemList:
			text += "{}|{}#".format(itemData[0], itemData[1])
		self.SetItemData(str(text))
		self.OnSetWhell(app.GetRandom(0, 9))

	def __StartWheel(self):
		net.SendChatPacket("/whell spin "+str(self.__children["currentDesign"]))
		#self.__Simulation()

	def SetWhellData(self, giftIndex, data):
		for j in range(10):
			self.__children["wheelItem"+str(j)].Clear()

		index = 0
		splitData = data.split("#")
		for splitText in splitData:
			splitItem = splitText.split("|")
			if len(splitItem) == 2:
				self.__children["wheelItem"+str(index)].LoadItem(splitItem[0], splitItem[1])
				index += 1

		self.__children["giftIndex"] = giftIndex
		self.__children["wheelRotation"] = self.GetRewardRotation(giftIndex)

		if self.__children["showAnimation"]:
			self.__children["wheelStep"] = app.GetRandom(10, 15)
		else:
			self.__children["wheelStep"] = 0
			self.__children["circleRotation"] = self.__children["wheelRotation"]
			self.__children["wheelCircle"].SetRotation(self.__children["circleRotation"])
			self.__UpdateSingleFortune()
			self.__SendServerDone()
		
		#if INFO_MODE:
		#	self.__children["debugText"].SetText("giftIndex: %d\n giftRotation: %d\nWheel Step: %d\nRotation %d\nIncrease Rotation: %.2f"%(self.__children["giftIndex"], self.__children["wheelRotation"], self.__children["wheelStep"], self.__children["circleRotation"], 0))


	def __UpdateSingleFortune(self):
		single_pos = [[164, 38, 0], [230, 63, 35], [270, 120, 70], [266, 188, 110], [226, 241, 142], [160, 262, 180], [98, 243, 215], [56, 189, 250], [53, 119, 285], [96, 61, 324]]
		selectedItem = single_pos[self.GetRotationToIndex(self.__children["circleRotation"])]
		self.__children["fortuneSingle"].SetRotation(selectedItem[2])
		self.__children["fortuneSingle"].SetPosition(selectedItem[0], selectedItem[1])

	def OnUpdate(self):
		currentDesign = self.__children["currentDesign"] if "currentDesign" in self.__children else 0
		if currentDesign != 0:
			global whellConfig
			whellData = whellConfig[currentDesign]
			totalItemCount = player.GetItemCountByVnum(whellData["item"])
			self.__children["wndItemSpecial"].SetItemSlot(0, whellData["item"], totalItemCount)
			self.__children["wndItemSpecial"].RefreshSlot()
			self.__children["specialItemInfo"].SetText("Mevcut" if totalItemCount > 0 else "Elinde yok")

		wheelStep = self.__children["wheelStep"] if "wheelStep" in self.__children else 0
		circleRotation = self.__children["circleRotation"] if "circleRotation" in self.__children else 0

		if wheelStep > 0:
			increaseValue = 0.5 * float((wheelStep*2))
			circleRotation += increaseValue
			self.__children["wheelCircle"].SetRotation(circleRotation)
			self.__UpdateSingleFortune()

			#if INFO_MODE:
			#	self.__children["debugText"].SetText("giftIndex: %d\n giftRotation: %d\nWheel Step: %d\nRotation %d\nIncrease Rotation: %.2f"%(self.__children["giftIndex"], self.__children["wheelRotation"], wheelStep, circleRotation, increaseValue))

			if circleRotation >= 360:
				if wheelStep > 1:
					wheelStep-= 1
				circleRotation= 0

			if wheelStep == 1 and self.__children["wheelRotation"] == circleRotation:
				wheelStep -= 1
				self.__SendServerDone()

			self.__children["wheelStep"] = wheelStep
			self.__children["circleRotation"] = circleRotation

	def Open(self, newDesign = 0):
		self.Show()
		self.SetTop()
		self.SetCenterPosition()


		if newDesign != self.__children["currentDesign"]:
			if (self.__children["wheelStep"] if "wheelStep" in self.__children else 0) > 0:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "You can't open other wheel when ur spin in progress!")
				return
			self.__PrepareDesign(newDesign)


	def Close(self):
		self.__CloseMessageWindow()

		if self.__children["wheelStep"] > 0:
			self.__children["wheelStep"] = 0
			self.__children["circleRotation"] = self.__children["wheelRotation"]
			self.__children["wheelCircle"].SetRotation(self.__children["circleRotation"])
			self.__UpdateSingleFortune()
			self.__SendServerDone()

		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

class MessageWindow(ui.BoardWithTitleBar):
	def Destroy(self):
		self.children = {}
		self.Hide()

	def __init__(self, itemVnum, itemCount):
		ui.BoardWithTitleBar.__init__(self)

		self.Destroy()
		self.SetTitleName("Cark")
		self.SetCloseEvent(self.Destroy)
		self.SetSize(210, 180)
		self.AddFlag("attach")
		self.AddFlag("movable")
		self.AddFlag("float")
		
		item.SelectItem(itemVnum)
		
		if itemCount > 1:
			text = "%s#x%d%s#%s"%(localeInfo.WHEEL_REWARD_TEXT, itemCount,item.GetItemName(), localeInfo.WHEEL_REWARD_TEXT_1)
		else:
			text = "%s#%s#%s"%(localeInfo.WHEEL_REWARD_TEXT,item.GetItemName(), localeInfo.WHEEL_REWARD_TEXT_1)

		multiText = CreateWindow(MultiTextLine(), self, (95, 45))
		multiText.SetTextType("horizontal#center")
		multiText.SetText(text)
		self.children["multiText"] = multiText

		itemIcon = CreateWindow(ui.ImageBox(), self, (105-16, 95), item.GetIconImageFileName())
		self.children["itemIcon"] = itemIcon

		self.children["itemCount"] = CreateWindow(ui.NumberLine(), itemIcon, (20, 20), str(itemCount))

		okBtn = CreateWindow(ui.Button(), self, (0, 0))
		okBtn.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		okBtn.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		okBtn.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		okBtn.SetText(localeInfo.UI_OK)
		okBtn.SetEvent(ui.__mem_func__(self.Destroy))
		okBtn.SetPosition(105-(okBtn.GetWidth()/2),135)
		self.children["okBtn"] = okBtn

		self.SetCenterPosition()
		self.Show()
		self.SetTop()

	def OnPressEscapeKey(self):
		self.Destroy()
		return True

class ItemTrailer(ui.Window):
	def __init__(self):
		ui.Window.__init__(self)
		self.Destroy()
	def Destroy(self):
		self.__children = {}

	def SetCurrentItem(self, itemVnum, itemCount):
		item.SelectItem(itemVnum)

		currentImg = self.__children["currentImg"] if "currentImg" in self.__children else None

		(x, y) = (0, 0) if not currentImg else currentImg.GetLocalPosition()

		if not currentImg:
			currentImg = CreateWindow(ui.ImageBox(), self, (x, y))

		currentImg.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__Over, "out")
		currentImg.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__Over, "in", itemVnum)
		currentImg.LoadImage(item.GetIconImageFileName())
		currentImg.SetPosition(x, y)
		currentImg.Show()
		self.__children["currentImg"] = currentImg

		currentNumberText = self.__children["currentNumberText"] if "currentNumberText" in self.__children else CreateWindow(ui.NumberLine(), currentImg, (20, 20))
		currentNumberText.SetNumber(str(itemCount))
		currentNumberText.SetPosition(20, 20)
		currentNumberText.Show()
		self.__children["currentNumberText"] = currentNumberText

	def __Over(self, overType, itemVnum = 0):
		interface = constInfo.GetInterfaceInstance()
		if not interface:
			return
		if overType == "out":
			interface.tooltipItem.HideToolTip()
		elif overType == "in":
			interface.tooltipItem.SetItemToolTip(itemVnum)

	def Clear(self):
		__needClearNames = ["currentImg", "currentNumberText", "itemList"]
		for childName in __needClearNames:
			if childName in self.__children:
				del self.__children[childName]

	def LoadItem(self, itemVnum, itemCount):
		(itemVnum, itemCount) = (int(itemVnum), int(itemCount))
		itemList = self.__children["itemList"] if "itemList" in self.__children else []
		if [itemVnum, itemCount] in itemList:
			return
		itemList.append([itemVnum, itemCount])
		self.__children["itemList"] = itemList
		if len(itemList) == 1:
			self.SetCurrentItem(itemVnum, itemCount)

	def GetNextItem(self, listIndex):
		itemList = self.__children["itemList"] if "itemList" in self.__children else []
		if listIndex >= len(itemList):
			if len(itemList) == 0:
				return (0, 0, 0)
			listIndex = 0
		return (listIndex, itemList[listIndex][0], itemList[listIndex][1])
	
	def OnUpdate(self):
		itemList = self.__children["itemList"] if "itemList" in self.__children else []
		imageIndex = self.__children["imageIndex"] if "imageIndex" in self.__children else 0

		if len(itemList) <= 1:
			self.__children["imageIndex"]=0
			return
		elif (self.__children["sleepTime"] if "sleepTime" in self.__children else 0) > app.GetTime():
			return

		alphaValue = self.__children["alphaValue"] if "alphaValue" in self.__children else 0

		if (self.__children["alphaStatus"] if "alphaStatus" in self.__children else False) == True:
			alphaValue -= 0.05
			if alphaValue < 0.3:
				alphaValue = 0.3
				self.__children["alphaStatus"] = False
				(imageIndex, itemVnum, itemCount) = self.GetNextItem(imageIndex + 1)
				if itemVnum != 0:
					self.SetCurrentItem(itemVnum, itemCount)
				self.__children["imageIndex"] = imageIndex
		else:
			alphaValue += 0.05
			if alphaValue > 1.0:
				self.__children["alphaStatus"] = True
				self.__children["sleepTime"] = app.GetTime() + 2.0

		self.__children["alphaValue"] = alphaValue

		currentImg = self.__children["currentImg"] if "currentImg" in self.__children else None
		if currentImg:
			currentImg.SetAlpha(alphaValue)

class MultiTextLine(ui.Window):
	def Destroy(self):
		self.textRules = {}
	def __init__(self):
		ui.Window.__init__(self)
		self.Destroy()
		self.AddFlag("not_pick")
		self.textRules["textRange"] = 15
		self.textRules["text"] = ""
		self.textRules["textType"] = ""
		self.textRules["fontName"] = ""
		self.textRules["hexColor"] = 0
		self.textRules["fontColor"] = 0
		self.textRules["outline"] = 0
	def SetTextType(self, textType):
		self.textRules["textType"] = textType
		self.Refresh()
	def SetTextRange(self, textRange):
		self.textRules["textRange"] = textRange
		self.Refresh()
	def SetOutline(self, outline):
		self.textRules["outline"] = outline
		self.Refresh()
	def SetPackedFontColor(self, hexColor):
		self.textRules["hexColor"] = hexColor
		self.Refresh()
	def SetFontColor(self, r, g, b):
		self.textRules["fontColor"] =[r, g, b]
		self.Refresh()
	def SetFontName(self, fontName):
		self.textRules["fontName"] = fontName
		self.Refresh()
	def SetText(self, newText):
		self.textRules["text"] = newText
		self.Refresh()
	def Refresh(self):
		textRules = self.textRules
		if textRules["text"] == "":
			return
		self.children=[]
		outline = textRules["outline"]
		fontColor = textRules["fontColor"]
		hexColor = textRules["hexColor"]
		yRange = textRules["textRange"]
		fontName = textRules["fontName"]
		textType = textRules["textType"].split("#")
		totalTextList = textRules["text"].split("#")

		(xPosition, yPosition) = (0, 0)
		width = 0
		for text in totalTextList:
			childText = ui.TextLine()
			childText.SetParent(self)
			childText.AddFlag("not_pick")
			childText.SetPosition(xPosition, yPosition)
			if fontName != "":
				childText.SetFontName(fontName)
			if hexColor != 0:
				childText.SetPackedFontColor(hexColor)
			if fontColor != 0:
				childText.SetFontColor(*fontColor)
			if outline:
				childText.SetOutline()
			self.AddTextType(childText, textType)
			childText.SetText(str(text))
			if childText.GetTextSize()[0] > width:
				width = childText.GetTextSize()[0]
			childText.Show()
			self.children.append(childText)
			yPosition+=yRange

	def AddTextType(self, text,  typeArg):
		if len(typeArg) != 2:
			return
		_typeDict = {
			"vertical": {
				"top":text.SetVerticalAlignTop,
				"bottom":text.SetVerticalAlignBottom,
				"center":text.SetVerticalAlignCenter,
			},
			"horizontal": {
				"left":text.SetHorizontalAlignLeft,
				"right":text.SetHorizontalAlignRight,
				"center":text.SetHorizontalAlignCenter,
			},
			"all_align": {
				"1" : [text.SetHorizontalAlignCenter,text.SetVerticalAlignCenter,text.SetWindowHorizontalAlignCenter,text.SetWindowVerticalAlignCenter],
			},
		}
		(firstToken, secondToken) = tuple(typeArg)
		if firstToken in _typeDict:
			textType = _typeDict[firstToken][secondToken] if secondToken in _typeDict[firstToken] else None
			if textType != None:
				if isinstance(textType, list):
					for rule in textType:
						rule()
				else:
					textType()

def CreateWindow(window, parent, windowPos, windowArgument = "", windowPositionRule = "", windowSize = (-1, -1), windowFontName = -1):

#	import dbg
#	dbg.TraceError("{} {} {} {} {} {}".format(parent, windowPos, windowArgument, windowPositionRule, windowSize, windowFontName))

	if parent:
		window.SetParent(parent)
	
	if windowSize != (-1, -1):
		window.SetSize(*windowSize)
	if windowPositionRule:
		splitList = windowPositionRule.split(":")
		if len(splitList) == 2:
			(type, mode) = (splitList[0], splitList[1])
			if type == "horizontal":
				if isinstance(window, ui.TextLine):
					if mode == "center":
						window.SetHorizontalAlignCenter()
					elif mode == "right":
						window.SetHorizontalAlignRight()
					elif mode == "left":
						window.SetHorizontalAlignLeft()
				else:
					if mode == "center":
						window.SetWindowHorizontalAlignCenter()
					elif mode == "right":
						window.SetWindowHorizontalAlignRight()
					elif mode == "left":
						window.SetWindowHorizontalAlignLeft()
			elif type == "vertical":
				if isinstance(window, ui.TextLine):
					if mode == "center":
						window.SetVerticalAlignCenter()
					elif mode == "top":
						window.SetVerticalAlignTop()
					elif mode == "bottom":
						window.SetVerticalAlignBottom()
				else:
					if mode == "top":
						window.SetWindowVerticalAlignTop()
					elif mode == "center":
						window.SetWindowVerticalAlignCenter()
					elif mode == "bottom":
						window.SetWindowVerticalAlignBottom()
	if windowArgument:
		if isinstance(window, ui.TextLine):
			if windowFontName != -1:
				window.SetFontName(windowFontName)
			window.SetText(windowArgument)
		elif isinstance(window, ui.NumberLine):
			window.SetNumber(windowArgument)
		elif isinstance(window, ui.ExpandedImageBox) or isinstance(window, ui.ImageBox):
			window.LoadImage(windowArgument if windowArgument.find("gr2") == -1 else "icon/item/27995.tga")
	window.SetPosition(*windowPos)
	window.Show()
	return window

class Grid: # from KeN
	def __init__(self, width, height):
		self.width = width
		self.height = height
		self.reset()
	def find_blank(self, width, height):
		if width > self.width or height > self.height:
			return -1

		for row in range(self.height):
			for col in range(self.width):
				index = row * self.width + col
				if self.is_empty(index, width, height):
					return index
		return -1
	def put(self, pos, width, height):
		if not self.is_empty(pos, width, height):
			return False
		for row in range(height):
			start = pos + (row * self.width)
			self.grid[start] = True
			col = 1
			while col < width:
				self.grid[start + col] = True
				col += 1
		return True
	def clear(self, pos, width, height):
		if pos < 0 or pos >= (self.width * self.height):
			return
		for row in range(height):
			start = pos + (row * self.width)
			self.grid[start] = True
			col = 1
			while col < width:
				self.grid[start + col] = False
				col += 1
	def is_empty(self, pos, width, height):
		if pos < 0:
			return False
		row = pos // self.width
		if (row + height) > self.height:
			return False
		if (pos + width) > ((row * self.width) + self.width):
			return False
		for row in range(height):
			start = pos + (row * self.width)
			if self.grid[start]:
				return False
			col = 1
			while col < width:
				if self.grid[start + col]:
					return False
				col += 1
		return True
	def get_size(self):
		return self.width * self.height
	def reset(self):
		self.grid = [False] * (self.width * self.height)
		#self.put(self.width,1,1) # fix from dracaryS
