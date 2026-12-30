import app
import ui

import localeInfo
import item
import player
import chat
import uiToolTip
import dbg
import net

ROOT = "d:/ymir work/ui/game/portable_biologist/"

CHANCE_POTION_VNUM = 71035
TIMER_POTION_VNUM = 72347

class ChooseBiologistReward(ui.ScriptWindow):
	def __init__(self, claimButton, index, rewards):
		ui.ScriptWindow.__init__(self)
		self.__LoadWindow()
		self.buttonList = []
		self.index = index
		self.claimButton = claimButton
		
		self.rewards = rewards.split(',')

		if self.board and self.chooseRewardThinboard:
			self.SetSize(205, (len(self.rewards) * 25) + 62)
			self.board.SetSize(205, (len(self.rewards) * 25) + 62)
			self.chooseRewardThinboard.SetSize(183, (len(self.rewards) * 25) - 2)

		for i, reward in enumerate(self.rewards):
			reward.strip()
			button = RewardButton(self.chooseRewardThinboard, i, reward)
			button.SetEvent(ui.__mem_func__(self.__OnClickRewardButton), i)
			self.buttonList.append(button)

	def __del__(self):
		ui.ScriptWindow.__del__(self)

		self.buttonList = []
		self.index = 0
		self.claimButton = None
		self.rewards = []

	def __LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/biologistrewardwindow.py")
		except:
			import exception
			exception.Abort("Load Script: UIScript/biologistrewardwindow.py")

		try:
			self.board = self.GetChild("Board")
			self.titleBar = self.GetChild("TitleBar")
			self.chooseRewardThinboard = self.GetChild("ChooseRewardThinboard")
			
		except:
			import exception
			exception.Abort("Bind Object: UIScript/biologistrewardwindow.py")

		try:
			self.titleBar.SetCloseEvent(ui.__mem_func__(self.Close))
		except:
			import exception
			exception.Abort("Bind Event: UIScript/biologistrewardwindow.py")
			
	def __OnClickRewardButton(self, i):
		net.SendBiologistRewPacket(self.index, i)
		self.Close()
			
	def OnPressEscapeKey(self):
		self.Close()
		return True

	def OnPressExitKey(self):
		self.Close()
		return True

	def Close(self):
		self.Hide()
		if self.claimButton:
			self.claimButton.SetUp()
			self.claimButton.Enable()

	def Open(self):
		self.SetCenterPosition()
		self.SetTop()
		self.Show()

class RewardButton(object):
	def __init__(self, parent, index, rewardText):
		self.parent = parent

		self.event = lambda *arg: None
		self.arg = 0

		button = ui.RadioButton()
		button.SetParent(parent)
		button.SetPosition(4, 5 + (22 * index))
		button.SetUpVisual(ROOT + "multiple_reward_normal.sub")
		button.SetOverVisual(ROOT + "multiple_reward_hover.sub")
		button.SetDownVisual(ROOT + "multiple_reward_down.sub")
		button.SetText(rewardText)
		button.Show()
		self.button = button

	def Show(self):
		if self.button:
			self.button.Show()

	def Hide(self):
		if self.button:
			self.button.Hide()

	def __del__(self):
		self.parent = None

		self.event = lambda *arg: None
		self.arg = 0

		self.button = None

	def SetEvent(self, event, arg):
		self.event = event
		self.arg = arg

		if self.button:
			self.button.SetEvent(self.event, self.arg)

	def GetObject(self):
		if self.button:
			return self.button

class PortableBiologistWindow(ui.ScriptWindow):
	POINT_DICT = {
		getattr(item, "POINT_DEF_BONUS", 94) : getattr(localeInfo, "POINT_DEF_BONUS", "Savunma +%%%d"),
		getattr(item, "POINT_ATT_BONUS", 93) : getattr(localeInfo, "POINT_ATT_BONUS", "Saldiri +%%%d"),
		getattr(item, "POINT_RESIST_WARRIOR", 59) : getattr(localeInfo, "POINT_RESIST_WARRIOR", "Savascilara karsi savunma +%%%d"),
		getattr(item, "POINT_RESIST_ASSASSIN", 60) : getattr(localeInfo, "POINT_RESIST_ASSASSIN", "Ninjalara karsi savunma +%%%d"),
		getattr(item, "POINT_RESIST_SURA", 61) : getattr(localeInfo, "POINT_RESIST_SURA", "Suralara karsi savunma +%%%d"),
		getattr(item, "POINT_RESIST_SHAMAN", 62) : getattr(localeInfo, "POINT_RESIST_SHAMAN", "Samanlara karsi savunma +%%%d"),
		getattr(item, "POINT_ATTBONUS_WARRIOR", 54) : getattr(localeInfo, "POINT_ATTBONUS_WARRIOR", "Savascilara karsi guclu +%%%d"),
		getattr(item, "POINT_ATTBONUS_ASSASSIN", 55) : getattr(localeInfo, "POINT_ATTBONUS_ASSASSIN", "Ninjalara karsi guclu +%%%d"),
		getattr(item, "POINT_ATTBONUS_SURA", 56) : getattr(localeInfo, "POINT_ATTBONUS_SURA", "Suralara karsi guclu +%%%d"),
		getattr(item, "POINT_ATTBONUS_SHAMAN", 57) : getattr(localeInfo, "POINT_ATTBONUS_SHAMAN", "Samanlara karsi guclu +%%%d"),
		getattr(item, "POINT_MAGIC_DEF_GRADE", 36) : getattr(localeInfo, "POINT_MAGIC_DEF_GRADE", "Buyu Savunmasi +%d"),
	}

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.__LoadWindow()

		self.index = -1
		self.itemVnum = 0
		self.itemCount = 0
		self.deliveredCount = 0
		self.cooldown = 0
		self.isChoose = False
		self.rewards = ""
		self.chooseWindow = None
		self.isChanceDown = False
		self.isTimerDown = False
		
		self.toolTipItem = uiToolTip.ItemToolTip()

	def __del__(self):
		ui.ScriptWindow.__del__(self)
		
		self.index = -1
		self.itemVnum = 0
		self.itemCount = 0
		self.deliveredCount = 0
		self.cooldown = 0
		self.isChoose = False
		self.rewards = ""
		self.chooseWindow = None
		self.isChanceDown = False
		self.isTimerDown = False
		
		self.toolTipItem = None

	def __LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/portablebiologistwindow.py")
		except:
			import exception
			exception.Abort("Load Script: UIScript/portablebiologistwindow.py")

		try:
			self.__BindObject()
		except:
			import exception
			exception.Abort("Bind Object: UIScript/portablebiologistwindow.py")

		try:
			self.__BindEvent()
		except:
			import exception
			exception.Abort("Bind Event: UIScript/portablebiologistwindow.py")
		
	def __BindObject(self):
		self.titleBar = self.GetChild("TitleBar")
		
		self.deliveryItemName = self.GetChild("DeliveryItemName")
		self.deliveryItemSlot = self.GetChild("DeliveryItemSlot")
		self.deliveredCountText = self.GetChild("DeliveredCountText")
		self.deliveredTimeText = self.GetChild("DeliveredTimeText")
		
		self.enableChanceButton = self.GetChild("EnableChanceButton")
		self.chanceItemSlot = self.GetChild("ChanceItemSlot")
		
		self.enableTimerButton = self.GetChild("EnableTimerButton")
		self.timerItemSlot = self.GetChild("TimerItemSlot")
		
		self.submitButton = self.GetChild("SubmitButton")
		self.submitText = self.GetChild("SubmitText")
		
		self.rewardText = self.GetChild("RewardText")
		self.rewardText2 = self.GetChild("RewardText2")

	def __BindEvent(self):
		self.titleBar.SetCloseEvent(ui.__mem_func__(self.Close))

		self.deliveryItemSlot.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInDeliveryItem))
		self.deliveryItemSlot.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutItem))
		self.submitButton.SetEvent(ui.__mem_func__(self.__OnSubmitButton))
		
		self.chanceItemSlot.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInChanceItem))
		self.chanceItemSlot.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutItem))
		
		self.enableChanceButton.SetEvent(ui.__mem_func__(self.__OnChanceButton))
		self.enableChanceButton.SetOverEvent(ui.__mem_func__(self.__OverButton), self.enableChanceButton)
		self.enableChanceButton.SetOverOutEvent(ui.__mem_func__(self.__OverButton), self.enableChanceButton)
		
		self.timerItemSlot.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInTimerItem))
		self.timerItemSlot.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutItem))
		
		self.enableTimerButton.SetEvent(ui.__mem_func__(self.__OnTimerButton))
		self.enableTimerButton.SetOverEvent(ui.__mem_func__(self.__OverButton), self.enableTimerButton)
		self.enableTimerButton.SetOverOutEvent(ui.__mem_func__(self.__OverButton), self.enableTimerButton)

	def __OverButton(self, button):
		if button == self.enableChanceButton and self.isChanceDown:
			button.Down()
		elif button == self.enableTimerButton and self.isTimerDown:
			button.Down()

	def OnUpdate(self):
		if self.deliveredTimeText and self.cooldown > app.GetGlobalTimeStamp():
			leftSec = max(0, self.cooldown - app.GetGlobalTimeStamp())
			self.deliveredTimeText.SetText(localeInfo.SecondToHMS(leftSec))
		
		if self.isChanceDown and self.enableChanceButton and player.GetItemCountByVnum(CHANCE_POTION_VNUM) == 0:
				self.isChanceDown = False
				self.enableChanceButton.Up()

		if self.isTimerDown and self.enableTimerButton and player.GetItemCountByVnum(TIMER_POTION_VNUM) == 0:
				self.isTimerDown = False
				self.enableTimerButton.SetUp()
			
	def __Initialize(self, index, itemVnum, deliveredCount, itemCount, itemTime, isChoose, rewards):
		self.index = index
		self.itemVnum = itemVnum
		self.deliveredCount = deliveredCount
		self.itemCount = itemCount
		self.cooldown = app.GetGlobalTimeStamp() + itemTime
		self.isChoose = isChoose
		
		if itemVnum > 0:
			item.SelectItem(itemVnum)
			self.deliveryItemName.SetText(item.GetItemName())
			
			width, height = item.GetItemSize()
			self.deliveryItemSlot.SetSlot(0, 0, width, height, item.GetIconImage())
			self.deliveryItemSlot.SetSlotCount(0, itemCount)
		
		self.deliveredCountText.SetText("%s/%s" % (deliveredCount, itemCount))
		self.deliveredTimeText.SetText(localeInfo.SecondToHMS(itemTime))
		
		item.SelectItem(CHANCE_POTION_VNUM)
		self.chanceItemSlot.SetSlot(0, 0, 1, 1, item.GetIconImage())
		self.chanceItemSlot.SetSlotCount(0, 1)
		
		item.SelectItem(TIMER_POTION_VNUM)
		self.timerItemSlot.SetSlot(0, 0, 1, 1, item.GetIconImage())
		self.timerItemSlot.SetSlotCount(0, 1)
		
		if deliveredCount < itemCount:
			self.submitText.SetText(localeInfo.BIOLOGIST_BUTTON_SUBMIT)
		else:
			self.submitText.SetText(localeInfo.BIOLOGIST_BUTTON_CLAIM)
		
		x = self.__ParseRewards(rewards)

		if x > 2:
			words = self.rewards.split(",")
			mid = (len(words) + 1) // 2

			self.rewardText.SetText(",".join(words[:mid]))
			self.rewardText2.SetText(",".join(words[mid:]).lstrip())
		else:
			self.rewardText.SetText(self.rewards)

	def __ParseRewards(self, s):
		self.rewards = ""

		elements = s.split(';')
		for index, element in enumerate(elements):
			parts = element.split(',')
			if len(parts) != 3:
				dbg.TraceError("PortableBiologist __ParseRewards: wrong reward type")
				continue

			bonusId = int(parts[0])
			bonusValue = int(parts[1])
			isCollect = bool(int(parts[2]))
			
			if index > 0:
				self.rewards += ", "
			
			if isCollect:
				tmpS = self.__GetPointString(bonusId, bonusValue)
			else:
				tmpS = self.toolTipItem.ExternGetAffectString(bonusId, bonusValue)
				
			self.rewards += tmpS
		
		return len(elements)

	def OnLoadRequest(self, index, itemVnum, deliveredCount, itemCount, itemTime, isChoose, rewards):
		self.__Initialize(index, itemVnum, deliveredCount, itemCount, itemTime, isChoose, rewards)
		self.submitButton.SetUp()
		self.submitButton.Enable()
		if False == self.IsShow():
			self.Open()
	
	def __OnSubmitButton(self):
		self.submitButton.Down()
		self.submitButton.Disable()
		
		if self.deliveredCount == self.itemCount:
			self.__OnClaimButton()
			return
		
		item.SelectItem(self.itemVnum)
		
		if player.GetItemCountByVnum(self.itemVnum) == 0:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.BIOLOGIST_NO_ITEM %(item.GetItemName()))
			self.submitButton.SetUp()
			self.submitButton.Enable()
			return
		
		if True == self.isChanceDown:
			if (player.GetItemCountByVnum(CHANCE_POTION_VNUM) == 0):
					item.SelectItem(CHANCE_POTION_VNUM)
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.BIOLOGIST_NO_ITEM %(item.GetItemName()))
					self.isChanceDown = False
					self.enableChanceButton.SetUp()
					self.submitButton.SetUp()
					self.submitButton.Enable()
					return
		
		if True == self.isTimerDown:
			if (player.GetItemCountByVnum(TIMER_POTION_VNUM) == 0):
					item.SelectItem(TIMER_POTION_VNUM)
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.BIOLOGIST_NO_ITEM %(item.GetItemName()))
					self.isTimerDown = False
					self.enableTimerButton.SetUp()
					self.submitButton.SetUp()
					self.submitButton.Enable()
					return
		
		if self.cooldown > app.GetGlobalTimeStamp() and not self.isTimerDown:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.BIOLOGIST_MUST_WAIT %(item.GetItemName()))
			self.submitButton.SetUp()
			self.submitButton.Enable()
			return
		
		net.SendBiologistReqPacket(self.index, self.isChanceDown, self.isTimerDown)
		
	def __OnClaimButton(self):
		if self.isChoose:
			self.chooseWindow = ChooseBiologistReward(self.submitButton, self.index, self.rewards)
			self.chooseWindow.Open()
		else:
			net.SendBiologistRewPacket(self.index, 0)
			
	def __OnChanceButton(self):
		if self.isChanceDown:
			self.isChanceDown = False
		else:
			if (player.GetItemCountByVnum(CHANCE_POTION_VNUM) == 0):
				item.SelectItem(CHANCE_POTION_VNUM)
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.BIOLOGIST_NO_ITEM %(item.GetItemName()))
			else:
				self.enableChanceButton.Down()
				self.isChanceDown = True
	
	def __OnTimerButton(self):
		if self.isTimerDown:
			self.isTimerDown = False
		else:
			if (player.GetItemCountByVnum(TIMER_POTION_VNUM) == 0):
				item.SelectItem(TIMER_POTION_VNUM)
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.BIOLOGIST_NO_ITEM %(item.GetItemName()))
			else:
				self.enableTimerButton.Down()
				self.isTimerDown = True
	
	def GetIndex(self):
		return self.index

	def __OnOverInDeliveryItem(self):
		if self.toolTipItem and self.itemVnum > 0:
			self.toolTipItem.ClearToolTip()
			self.toolTipItem.SetItemToolTip(self.itemVnum)

	def __OnOverOutItem(self):
		if self.toolTipItem:
			self.toolTipItem.HideToolTip()
			
	def __OnOverInChanceItem(self):
		if self.toolTipItem:
			self.toolTipItem.ClearToolTip()
			self.toolTipItem.SetItemToolTip(CHANCE_POTION_VNUM)
	
	def __OnOverInTimerItem(self):
		if self.toolTipItem:
			self.toolTipItem.ClearToolTip()
			self.toolTipItem.SetItemToolTip(TIMER_POTION_VNUM)
			
	def __GetPointString(self, pointType, pointValue):
		if 0 == pointType or 0 == pointValue:
			return None

		try:
			return self.POINT_DICT[pointType] % (pointValue)
		except KeyError:
			return "UNKNOWN_TYPE[%s] %s" % (pointType, pointValue)

	def SetItemToolTip(self, toolTip):
		self.toolTipItem = toolTip

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def OnPressExitKey(self):
		self.Close()
		return True

	def ForceClose(self):
		self.index = -1
		self.Close()

	def Close(self):
		self.Hide()
		if self.chooseWindow:
			self.chooseWindow.Close()

	def Open(self):
		self.SetCenterPosition()
		self.SetTop()
		self.Show()
