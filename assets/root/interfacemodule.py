##
## Interface
##
import constInfo
import systemSetting
import wndMgr
import chat
import app
import player
import uiTaskBar
import uiCharacter
import uiInventory
import uiDragonSoul
import uiChat
import uiMessenger
import guild

import ui
import uiHelp
if getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
	import uiikashop
if getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0):
	import uiportablebiologist
import uiwheeloffortune
import uiWhisper
import uiPointReset
import uiShop
import uiExchange
import uiSystem
import uiRestart
import uiToolTip
import uiMiniMap
import uiParty
import uiSafebox
if getattr(app, "ENABLE_CHEST_INFO_SYSTEM", 0):
	import uichestdrop
import uiGuild
import uiQuest
import uiPrivateShopBuilder
import uiCommon
import uiRefine
import uiEquipmentDialog
import uiGameButton
import uiTip
import uiCubeRenewal
if getattr(app, "ENABLE_NEW_BATTLE_PASS", 0):
	import uinewbattlepass
if getattr(app, "ENABLE_REWARD_SYSTEM", 0):
	import uireward
if getattr(app, "BL_67_ATTR", 0):
	import uiattr67add
if getattr(app, "ENABLE_TREASURE_HUNT", 0):
	import uitreasurehunt
	import uitreasurehuntdungeon
try:
	import ui12zi
except Exception:
	ui12zi = None
import miniMap
# ACCESSORY_REFINE_ADD_METIN_STONE
import uiselectitem
# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE
import uiScriptLocale

import event
import localeInfo
if getattr(app, "ENABLE_SWITCHBOT", 0):
	import uiswitchbot

IsQBHide = 0
class Interface(object):
	CHARACTER_STATUS_TAB = 1
	CHARACTER_SKILL_TAB = 2
	
	def __init__(self):
		systemSetting.SetInterfaceHandler(self)
		self.windowOpenPosition = 0
		self.dlgWhisperWithoutTarget = None
		self.inputDialog = None
		self.tipBoard = None
		self.bigBoard = None
		self.missionBoard = None
		# MR-11: Suppress quest button when quest dialog is open to prevent quest button flashing
		self.questButtonSuppressed = False
		# MR-11: -- END OF -- Suppress quest button when quest dialog is open to prevent quest button flashing

		# ITEM_MALL
		self.mallPageDlg = None
		# END_OF_ITEM_MALL

		self.wndWeb = None
		self.wndTaskBar = None
		self.wndCharacter = None
		self.wndInventory = None
		self.wndExpandedTaskBar = None
		self.wndDragonSoul = None
		self.wndDragonSoulRefine = None
		if getattr(app, "ENABLE_CHEST_INFO_SYSTEM", 0):
			self.dlgChestDrop = None
		self.wndChat = None
		self.wndMessenger = None
		self.wndMiniMap = None
		self.wndWheelofFortune = None
		self.wndSwitchbot = None
		self.wndGuild = None
		self.wndGuildBuilding = None

		self.listGMName = {}
		self.wndQuestWindow = {}
		self.wndQuestWindowNewKey = 0
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}
		if getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
			self.wndIkashopBusiness = None
			self.wndIkashopSearchShop = None
			if getattr(app, "EXTEND_IKASHOP_ULTIMATE", 0):
				self.wndIkashopShopSkin = None
		if getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0):
			self.wndPortableBio = None
		if getattr(app, "ENABLE_NEW_BATTLE_PASS", 0):
			self.wndBattlePass = None
			self.wndBattlePassButton = None
		if getattr(app, "ENABLE_REWARD_SYSTEM", 0):
			self.wndReward = None
		if getattr(app, "BL_67_ATTR", 0):
			self.wndAttr67Add = None
		if getattr(app, "ENABLE_TREASURE_HUNT", 0):
			self.wndTreasureIsland = None
			self.wndTreasureHunt = None
		event.SetInterfaceWindow(self)

	def __del__(self):
		systemSetting.DestroyInterfaceHandler()
		event.SetInterfaceWindow(None)

	################################
	## Make Windows & Dialogs
	def __MakeUICurtain(self):
		wndUICurtain = ui.Bar("TOP_MOST")
		wndUICurtain.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		wndUICurtain.SetColor(0x77000000)
		wndUICurtain.Hide()
		self.wndUICurtain = wndUICurtain

	def __MakeMessengerWindow(self):
		self.wndMessenger = uiMessenger.MessengerWindow()

		from _weakref import proxy
		self.wndMessenger.SetWhisperButtonEvent(lambda n,i=proxy(self):i.OpenWhisperDialog(n))
		self.wndMessenger.SetGuildButtonEvent(ui.__mem_func__(self.ToggleGuildWindow))

	def __MakeGuildWindow(self):
		self.wndGuild = uiGuild.GuildWindow()

	def __MakeChatWindow(self):
		wndChat = uiChat.ChatWindow()
		
		wndChat.SetSize(wndChat.CHAT_WINDOW_WIDTH, 0)
		wndChat.SetPosition(wndMgr.GetScreenWidth() // 2 - wndChat.CHAT_WINDOW_WIDTH // 2, wndMgr.GetScreenHeight() - wndChat.EDIT_LINE_HEIGHT - 37)
		wndChat.SetHeight(200)
		wndChat.Refresh()
		wndChat.Show()

		self.wndChat = wndChat
		self.wndChat.BindInterface(self)
		self.wndChat.SetSendWhisperEvent(ui.__mem_func__(self.OpenWhisperDialogWithoutTarget))
		self.wndChat.SetOpenChatLogEvent(ui.__mem_func__(self.ToggleChatLogWindow))

	def __MakeTaskBar(self):
		wndTaskBar = uiTaskBar.TaskBar()
		wndTaskBar.LoadWindow()
		self.wndTaskBar = wndTaskBar
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHARACTER, ui.__mem_func__(self.ToggleCharacterWindowStatusPage))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_INVENTORY, ui.__mem_func__(self.ToggleInventoryWindow))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_MESSENGER, ui.__mem_func__(self.ToggleMessenger))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SYSTEM, ui.__mem_func__(self.ToggleSystemDialog))
		if constInfo.ENABLE_ANTI_EXP:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_ANTI_EXP, ui.__mem_func__(self.ToggleAntiExpDialog))
		import app
		if uiTaskBar.TaskBar.IS_EXPANDED:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_EXPAND, ui.__mem_func__(self.ToggleExpandedButton))
			self.wndExpandedTaskBar = uiTaskBar.ExpandedTaskBar()
			self.wndExpandedTaskBar.LoadWindow()
			self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, ui.__mem_func__(self.ToggleDragonSoulWindow))
			if getattr(app, "ENABLE_QUICKSLOT_IMPROVE", 0):
				self.wndTaskBar.SetExpandedQuickSlotToggleEvent(ui.__mem_func__(self.wndExpandedTaskBar.AdjustPositionByExpansion))
			if uiTaskBar.ExpandedTaskBar.BUTTON_SWITCHBOT in self.wndExpandedTaskBar.toggleButtonDict:
				self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_SWITCHBOT, ui.__mem_func__(self.ToggleSwitchbotWindow))
			if uiTaskBar.ExpandedTaskBar.BUTTON_BIOLOGIST in self.wndExpandedTaskBar.toggleButtonDict and getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0):
				self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_BIOLOGIST, ui.__mem_func__(self.TogglePortableBioWindow))
			if uiTaskBar.ExpandedTaskBar.BUTTON_OFFLINESHOP in self.wndExpandedTaskBar.toggleButtonDict and getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
				self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_OFFLINESHOP, ui.__mem_func__(self.ToggleIkashopBusinessBoard))
			if uiTaskBar.ExpandedTaskBar.BUTTON_AUTOSHOUT in self.wndExpandedTaskBar.toggleButtonDict and getattr(app, "AUTO_SHOUT", 0):
				self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_AUTOSHOUT, ui.__mem_func__(self.ToggleAutoShoutWindow))
			if uiTaskBar.ExpandedTaskBar.BUTTON_SERVERFIRST in self.wndExpandedTaskBar.toggleButtonDict and getattr(app, "ENABLE_REWARD_SYSTEM", 0):
				self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_SERVERFIRST, ui.__mem_func__(self.OpenRewardWindow))

		else:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHAT, ui.__mem_func__(self.ToggleChat))
		
		self.wndEnergyBar = None
		if app.ENABLE_ENERGY_SYSTEM:
			wndEnergyBar = uiTaskBar.EnergyBar()
			wndEnergyBar.LoadWindow()
			self.wndEnergyBar = wndEnergyBar	

	def __MakeParty(self):
		wndParty = uiParty.PartyWindow()
		wndParty.Hide()
		self.wndParty = wndParty

	def __MakeGameButtonWindow(self):
		wndGameButton = uiGameButton.GameButtonWindow()
		wndGameButton.SetTop()
		wndGameButton.Show()
		wndGameButton.SetButtonEvent("STATUS", ui.__mem_func__(self.__OnClickStatusPlusButton))
		wndGameButton.SetButtonEvent("SKILL", ui.__mem_func__(self.__OnClickSkillPlusButton))
		wndGameButton.SetButtonEvent("QUEST", ui.__mem_func__(self.__OnClickQuestButton))
		wndGameButton.SetButtonEvent("HELP", ui.__mem_func__(self.__OnClickHelpButton))
		wndGameButton.SetButtonEvent("BUILD", ui.__mem_func__(self.__OnClickBuildButton))

		self.wndGameButton = wndGameButton

	def __IsChatOpen(self):
		return True
		
	def __MakeWindows(self):
		if getattr(app, "ENABLE_TREASURE_HUNT", 0):
			self.__MakeTreasureIslandWindow()
		wndCharacter = uiCharacter.CharacterWindow()
		wndInventory = uiInventory.InventoryWindow()
		wndInventory.BindInterfaceClass(self)
		wndExtendedInventory = None
		if getattr(app, "WJ_SPLIT_INVENTORY_SYSTEM", 0):
			wndExtendedInventory = uiInventory.ExtendedInventoryWindow()
			wndExtendedInventory.BindInterfaceClass(self)
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			wndDragonSoul = uiDragonSoul.DragonSoulWindow()	
			wndDragonSoul.BindInterfaceClass(self)
			wndDragonSoulRefine = uiDragonSoul.DragonSoulRefineWindow()
		else:
			wndDragonSoul = None
			wndDragonSoulRefine = None
 
		wndMiniMap = uiMiniMap.MiniMap()
		wndSafebox = uiSafebox.SafeboxWindow()
		
		# ITEM_MALL
		wndMall = uiSafebox.MallWindow()
		self.wndMall = wndMall
		# END_OF_ITEM_MALL

		wndChatLog = uiChat.ChatLogWindow()
		wndChatLog.BindInterface(self)
		
		self.wndCharacter = wndCharacter
		self.wndInventory = wndInventory
		self.wndExtendedInventory = wndExtendedInventory
		self.wndDragonSoul = wndDragonSoul
		self.wndDragonSoulRefine = wndDragonSoulRefine
		self.wndMiniMap = wndMiniMap
		self.wndSafebox = wndSafebox
		self.wndChatLog = wndChatLog
		if getattr(app, "ENABLE_NEW_BATTLE_PASS", 0):
			self.wndBattlePass = uinewbattlepass.BattlePassWindow()
			wndBattlePassButton = ui.Button()
			wndBattlePassButton.SetUpVisual("d:/ymir work/battle_pass/1open_battlepass.tga")
			wndBattlePassButton.SetOverVisual("d:/ymir work/battle_pass/1open_battlepass_over.tga")
			wndBattlePassButton.SetDownVisual("d:/ymir work/battle_pass/1open_battlepass_down.tga")
			wndBattlePassButton.SetPosition(wndMgr.GetScreenWidth() - 117, 185)
			wndBattlePassButton.SetEvent(ui.__mem_func__(self.OpenBattlePass))
			wndBattlePassButton.Hide()
			self.wndBattlePassButton = wndBattlePassButton
		if getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
			self.wndIkashopBusiness = uiikashop.IkarusShopBusinessBoard()
			self.wndIkashopSearchShop = uiikashop.IkarusSearchShopBoard()
			if getattr(app, "EXTEND_IKASHOP_PRO", 0):
				from _weakref import proxy
				self.wndIkashopSearchShop.SetOpenWhisper(lambda name, _s=proxy(self): _s.OpenWhisperDialog(name))
			if getattr(app, "EXTEND_IKASHOP_ULTIMATE", 0):
				self.wndIkashopShopSkin = uiikashop.IkarusShopSkinBoard()
		if getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0):
			self.wndPortableBio = uiportablebiologist.PortableBiologistWindow()
		self.wndBead = None
		self.wnd12ziTimer = None
		self.wnd12ziReward = None
		if ui12zi:
			try:
				self.wndBead = ui12zi.BeadWindow()
				self.wndBead.Show()
			except Exception as e:
				import dbg
				dbg.TraceError("BeadWindow init failed: %s" % str(e))
			try:
				self.wnd12ziTimer = ui12zi.FloorLimitTimeWindow()
				self.wnd12ziTimer.Hide()
			except Exception as e:
				import dbg
				dbg.TraceError("FloorLimitTimeWindow init failed: %s" % str(e))
			try:
				self.wnd12ziReward = ui12zi.Reward12ziWindow()
				self.wnd12ziReward.SetItemToolTip(self.tooltipItem)
				self.wnd12ziReward.Hide()
			except Exception as e:
				import dbg
				dbg.TraceError("Reward12ziWindow init failed: %s" % str(e))
		
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)
			self.wndDragonSoulRefine.SetInventoryWindows(self.wndInventory, self.wndDragonSoul)
			self.wndInventory.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)
		if getattr(app, "ENABLE_SWITCHBOT", 0):
			self.wndSwitchbot = uiswitchbot.SwitchbotWindow()

	def __MakeDialogs(self):
		self.dlgExchange = uiExchange.ExchangeDialog()
		self.dlgExchange.LoadDialog()
		self.dlgExchange.SetCenterPosition()
		self.dlgExchange.Hide()

		self.dlgPointReset = uiPointReset.PointResetDialog()
		self.dlgPointReset.LoadDialog()
		self.dlgPointReset.Hide()

		self.dlgShop = uiShop.ShopDialog()
		self.dlgShop.LoadDialog()
		self.dlgShop.Hide()

		self.dlgRestart = uiRestart.RestartDialog()
		self.dlgRestart.LoadDialog()
		self.dlgRestart.Hide()

		self.dlgSystem = uiSystem.SystemDialog()
		self.dlgSystem.LoadDialog()
		self.dlgSystem.SetOpenHelpWindowEvent(ui.__mem_func__(self.OpenHelpWindow))

		self.dlgSystem.Hide()

		self.dlgPassword = uiSafebox.PasswordDialog()
		self.dlgPassword.Hide()

		self.hyperlinkItemTooltip = uiToolTip.HyperlinkItemToolTip()
		self.hyperlinkItemTooltip.Hide()

		self.tooltipItem = uiToolTip.ItemToolTip()
		self.tooltipItem.Hide()

		self.tooltipSkill = uiToolTip.SkillToolTip()
		self.tooltipSkill.Hide()

		self.privateShopBuilder = uiPrivateShopBuilder.PrivateShopBuilder()
		self.privateShopBuilder.Hide()

		self.dlgRefineNew = uiRefine.RefineDialogNew()
		self.dlgRefineNew.Hide()

	def __MakeHelpWindow(self):
		self.wndHelp = uiHelp.HelpWindow()
		self.wndHelp.LoadDialog()
		self.wndHelp.SetCloseEvent(ui.__mem_func__(self.CloseHelpWindow))
		self.wndHelp.Hide()

	def __MakeTipBoard(self):
		self.tipBoard = uiTip.TipBoard()
		self.tipBoard.Hide()

		self.bigBoard = uiTip.BigBoard()
		self.bigBoard.Hide()

		self.missionBoard = uiTip.MissionBoard()
		self.missionBoard.Hide()

	def __MakeWebWindow(self):
		import uiWeb
		self.wndWeb = uiWeb.WebWindow()
		self.wndWeb.LoadWindow()
		self.wndWeb.Hide()

	def __MakeCubeWindow(self):
		self.wndCube = uiCubeRenewal.CubeRenewalWindows()
		self.wndCube.LoadWindow()
		self.wndCube.Hide()

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def __MakeItemSelectWindow(self):
		self.wndItemSelect = uiselectitem.SelectItemWindow()
		self.wndItemSelect.Hide()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE
				
	def MakeInterface(self):
		self.__MakeMessengerWindow()
		self.__MakeGuildWindow()
		self.__MakeChatWindow()
		self.__MakeParty()
		self.__MakeWindows()
		self.__MakeDialogs()

		self.__MakeUICurtain()
		self.__MakeTaskBar()
		self.__MakeGameButtonWindow()
		self.__MakeHelpWindow()
		self.__MakeTipBoard()
		self.__MakeWebWindow()
		self.__MakeCubeWindow()
		
		
		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.__MakeItemSelectWindow()
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}

		self.wndMessenger.InitializeHandler()

		self.wndInventory.SetItemToolTip(self.tooltipItem)
		if getattr(self, "wndExtendedInventory", None):
			self.wndExtendedInventory.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetItemToolTip(self.tooltipItem)
			self.wndDragonSoulRefine.SetItemToolTip(self.tooltipItem)

		self.wndSafebox.SetItemToolTip(self.tooltipItem)
		self.wndCube.SetItemToolTip(self.tooltipItem)
		if getattr(app, "ENABLE_SWITCHBOT", 0) and self.wndSwitchbot:
			self.wndSwitchbot.SetItemToolTip(self.tooltipItem)

		# ITEM_MALL
		self.wndMall.SetItemToolTip(self.tooltipItem)
		# END_OF_ITEM_MALL

		self.wndCharacter.SetSkillToolTip(self.tooltipSkill)
		if hasattr(self.wndCharacter, "SetQuestLetterGetter"):
			self.wndCharacter.SetQuestLetterGetter(lambda: self.questButtonList)
		self.wndTaskBar.SetItemToolTip(self.tooltipItem)
		self.wndTaskBar.SetSkillToolTip(self.tooltipSkill)
		self.wndGuild.SetSkillToolTip(self.tooltipSkill)

		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.wndItemSelect.SetItemToolTip(self.tooltipItem)
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.dlgShop.SetItemToolTip(self.tooltipItem)
		self.dlgExchange.SetItemToolTip(self.tooltipItem)
		self.privateShopBuilder.SetItemToolTip(self.tooltipItem)
		if getattr(app, "ENABLE_CHEST_INFO_SYSTEM", 0):
			self.dlgChestDrop = uichestdrop.ChestDropWindow()
			self.dlgChestDrop.SetItemToolTip(self.tooltipItem)
		else:
			self.dlgChestDrop = None

		self.__InitWhisper()
		self.DRAGON_SOUL_IS_QUALIFIED = False

	def MakeHyperlinkTooltip(self, hyperlink):
		tokens = hyperlink.split(":")
		if tokens and len(tokens):
			type = tokens[0]
			if "item" == type:
				self.hyperlinkItemTooltip.SetHyperlinkItem(tokens)
			elif "pm" == type and len(tokens) > 1:
				targetName = tokens[1]
				import player
				if targetName and targetName != player.GetName():
					self.OpenWhisperDialog(targetName)

	## Make Windows & Dialogs
	################################

	def Close(self):
		if getattr(self, "wndBead", None):
			self.wndBead.Destroy()
			self.wndBead = None
		if getattr(self, "wnd12ziTimer", None):
			self.wnd12ziTimer.Destroy()
			self.wnd12ziTimer = None
		if getattr(self, "wnd12ziReward", None):
			self.wnd12ziReward.Destroy()
			self.wnd12ziReward = None
		if self.dlgWhisperWithoutTarget:
			self.dlgWhisperWithoutTarget.Destroy()
			del self.dlgWhisperWithoutTarget

		if "QuestCurtain" in uiQuest.QuestDialog.__dict__:
			uiQuest.QuestDialog.QuestCurtain.Close()

		if self.wndQuestWindow:
			for key, eachQuestWindow in list(self.wndQuestWindow.items()):
				eachQuestWindow.nextCurtainMode = -1
				eachQuestWindow.CloseSelf()
				eachQuestWindow = None
		self.wndQuestWindow = {}
		self.HideAllQuestButton()
		if getattr(self, "questSummaryBtn", None):
			self.questSummaryBtn.Hide()
			self.questSummaryBtn = None

		if self.wndChat:
			self.wndChat.Destroy()

		if self.wndWheelofFortune:
			self.wndWheelofFortune.Hide()
			self.wndWheelofFortune.Destroy()
			self.wndWheelofFortune = None

		if getattr(self, "wndExtendedInventory", None):
			self.wndExtendedInventory.Destroy()
			self.wndExtendedInventory = None

		if self.wndTaskBar:
			self.wndTaskBar.Destroy()
		
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Destroy()
			
		if self.wndEnergyBar:
			self.wndEnergyBar.Destroy()

		if self.wndCharacter:
			self.wndCharacter.Destroy()

		if self.wndInventory:
			self.wndInventory.Destroy()
			
		if self.wndDragonSoul:
			self.wndDragonSoul.Destroy()

		if self.wndDragonSoulRefine:
			self.wndDragonSoulRefine.Destroy()

		if getattr(app, "ENABLE_CHEST_INFO_SYSTEM", 0) and self.dlgChestDrop:
			self.dlgChestDrop.Hide()
			self.dlgChestDrop.Destroy()
			self.dlgChestDrop = None

		if self.dlgExchange:
			self.dlgExchange.Destroy()

		if self.dlgPointReset:
			self.dlgPointReset.Destroy()

		if self.dlgShop:
			self.dlgShop.Destroy()

		if self.dlgRestart:
			self.dlgRestart.Destroy()

		if self.dlgSystem:
			self.dlgSystem.Destroy()

		if self.dlgPassword:
			self.dlgPassword.Destroy()

		if self.wndMiniMap:
			self.wndMiniMap.Destroy()

		if self.wndSafebox:
			self.wndSafebox.Destroy()

		if self.wndWeb:
			self.wndWeb.Destroy()
			self.wndWeb = None

		if self.wndMall:
			self.wndMall.Destroy()

		if self.wndParty:
			self.wndParty.Destroy()

		if self.wndHelp:
			self.wndHelp.Destroy()

		if self.wndCube:
			self.wndCube.Destroy()
		if getattr(app, "ENABLE_NEW_BATTLE_PASS", 0):
			if self.wndBattlePass:
				self.wndBattlePass.Destroy()
				self.wndBattlePass = None
			if self.wndBattlePassButton:
				self.wndBattlePassButton.Hide()
				self.wndBattlePassButton = None
		if getattr(app, "ENABLE_REWARD_SYSTEM", 0):
			if self.wndReward:
				self.wndReward.Hide()
				self.wndReward.Destroy()
				self.wndReward = None
		if getattr(app, "BL_67_ATTR", 0):
			if self.wndAttr67Add:
				self.wndAttr67Add.Destroy()
				self.wndAttr67Add = None
		if getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
			if self.wndIkashopBusiness:
				self.wndIkashopBusiness.Destroy()
				self.wndIkashopBusiness = None
			if self.wndIkashopSearchShop:
				self.wndIkashopSearchShop.Destroy()
				self.wndIkashopSearchShop = None
			if getattr(app, "EXTEND_IKASHOP_ULTIMATE", 0):
				if self.wndIkashopShopSkin:
					self.wndIkashopShopSkin.Destroy()
					self.wndIkashopShopSkin = None
		if getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0) and self.wndPortableBio:
			self.wndPortableBio.Destroy()
			self.wndPortableBio = None
			

		if self.wndMessenger:
			self.wndMessenger.Destroy()

		if self.wndGuild:
			self.wndGuild.Destroy()

		if self.privateShopBuilder:
			self.privateShopBuilder.Destroy()

		if self.dlgRefineNew:
			self.dlgRefineNew.Destroy()

		if self.wndGuildBuilding:
			self.wndGuildBuilding.Destroy()

		if self.wndGameButton:
			self.wndGameButton.Destroy()

		# ITEM_MALL
		if self.mallPageDlg:
			self.mallPageDlg.Destroy()
		# END_OF_ITEM_MALL

		# ACCESSORY_REFINE_ADD_METIN_STONE
		if self.wndItemSelect:
			self.wndItemSelect.Destroy()
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		if getattr(app, "ENABLE_SWITCHBOT", 0) and self.wndSwitchbot:
			self.wndSwitchbot.Destroy()
		self.wndChatLog.Destroy()
		for btn in self.questButtonList:
			btn.SetEvent(0)
		for btn in self.whisperButtonList:
			btn.SetEvent(0)
		for dlg in list(self.whisperDialogDict.values()):
			dlg.Destroy()
		for brd in list(self.guildScoreBoardDict.values()):
			brd.Destroy()
		for dlg in list(self.equipmentDialogDict.values()):
			dlg.Destroy()

		# ITEM_MALL
		del self.mallPageDlg
		# END_OF_ITEM_MALL

		del self.wndGuild
		del self.wndMessenger
		del self.wndUICurtain
		del self.wndChat
		del self.wndTaskBar
		if self.wndExpandedTaskBar:
			del self.wndExpandedTaskBar
		del self.wndEnergyBar
		del self.wndCharacter
		del self.wndInventory
		if self.wndDragonSoul:
			del self.wndDragonSoul
		if self.wndDragonSoulRefine:
			del self.wndDragonSoulRefine
		del self.dlgExchange
		del self.dlgPointReset
		del self.dlgShop
		del self.dlgRestart
		del self.dlgSystem
		del self.dlgPassword
		del self.hyperlinkItemTooltip
		del self.tooltipItem
		del self.tooltipSkill
		del self.wndMiniMap
		del self.wndSafebox
		del self.wndMall
		del self.wndParty
		del self.wndHelp
		del self.wndCube
		del self.privateShopBuilder
		del self.inputDialog
		del self.wndChatLog
		del self.dlgRefineNew
		del self.wndGuildBuilding
		del self.wndGameButton
		del self.tipBoard
		del self.bigBoard
		if hasattr(self, "missionBoard"):
			del self.missionBoard
		del self.wndItemSelect
		if getattr(app, "ENABLE_SWITCHBOT", 0) and hasattr(self, "wndSwitchbot"):
			del self.wndSwitchbot

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}

		uiChat.DestroyChatInputSetWindow()

	## Skill
	def OnUseSkill(self, slotIndex, coolTime):
		self.wndCharacter.OnUseSkill(slotIndex, coolTime)
		self.wndTaskBar.OnUseSkill(slotIndex, coolTime)
		self.wndGuild.OnUseSkill(slotIndex, coolTime)

	def OnActivateSkill(self, slotIndex):
		self.wndCharacter.OnActivateSkill(slotIndex)
		self.wndTaskBar.OnActivateSkill(slotIndex)

	def OnDeactivateSkill(self, slotIndex):
		self.wndCharacter.OnDeactivateSkill(slotIndex)
		self.wndTaskBar.OnDeactivateSkill(slotIndex)

	def OnChangeCurrentSkill(self, skillSlotNumber):
		self.wndTaskBar.OnChangeCurrentSkill(skillSlotNumber)

	def	SkillClearCoolTime(self, slotIndex):
		self.wndCharacter.SkillClearCoolTime(slotIndex)
		self.wndTaskBar.SkillClearCoolTime(slotIndex)

	def SelectMouseButtonEvent(self, dir, event):
		self.wndTaskBar.SelectMouseButtonEvent(dir, event)

	## Refresh
	def RefreshAlignment(self):
		self.wndCharacter.RefreshAlignment()

	def RefreshStatus(self):
		self.wndTaskBar.RefreshStatus()
		self.wndCharacter.RefreshStatus()
		self.wndInventory.RefreshStatus()
		if self.wndEnergyBar:
			self.wndEnergyBar.RefreshStatus()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshStatus()

	def RefreshStamina(self):
		self.wndTaskBar.RefreshStamina()

	def RefreshSkill(self):
		self.wndCharacter.RefreshSkill()
		self.wndTaskBar.RefreshSkill()

	def RefreshInventory(self):
		self.wndTaskBar.RefreshQuickSlot()
		self.wndInventory.RefreshItemSlot()
		if getattr(self, "wndExtendedInventory", None):
			self.wndExtendedInventory.RefreshItemSlot()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshItemSlot()

	if getattr(app, "ENABLE_QUICKSLOT_IMPROVE", 0):
		def SetQuickPageEvent(self, event):
			self.wndTaskBar.SetQuickPageEvent(event)

		def ApplyQuickSlotState(self):
			self.wndTaskBar.ApplyQuickSlotState()

	def SetInventoryPageKilit(self):
		if getattr(self, "wndInventory", None) and hasattr(self.wndInventory, "RefreshInventoryLock"):
			self.wndInventory.RefreshInventoryLock()

	def RefreshCharacter(self): ## Refresh character face in Character page, full body in Inventory page, etc.
		self.wndCharacter.RefreshCharacter()
		self.wndTaskBar.RefreshQuickSlot()

	def RefreshQuest(self):
		self.wndCharacter.RefreshQuest()

	def RefreshSafebox(self):
		self.wndSafebox.RefreshSafebox()

	# ITEM_MALL
	def RefreshMall(self):
		self.wndMall.RefreshMall()

	def OpenItemMall(self):
		if not self.mallPageDlg:
			self.mallPageDlg = uiShop.MallPageDialog()

		self.mallPageDlg.Open()
	# END_OF_ITEM_MALL

	def RefreshMessenger(self):
		self.wndMessenger.RefreshMessenger()

	def RefreshGuildInfoPage(self):
		self.wndGuild.RefreshGuildInfoPage()

	def RefreshGuildBoardPage(self):
		self.wndGuild.RefreshGuildBoardPage()

	def RefreshGuildMemberPage(self):
		self.wndGuild.RefreshGuildMemberPage()

	def RefreshGuildMemberPageGradeComboBox(self):
		self.wndGuild.RefreshGuildMemberPageGradeComboBox()

	def RefreshGuildSkillPage(self):
		self.wndGuild.RefreshGuildSkillPage()

	def RefreshGuildGradePage(self):
		self.wndGuild.RefreshGuildGradePage()

	def DeleteGuild(self):
		self.wndMessenger.ClearGuildMember()
		self.wndGuild.DeleteGuild()

	def OnBlockMode(self, mode):
		self.dlgSystem.OnBlockMode(mode)

	## Calling Functions
	# PointReset
	def OpenPointResetDialog(self):
		self.dlgPointReset.Show()
		self.dlgPointReset.SetTop()

	def ClosePointResetDialog(self):
		self.dlgPointReset.Close()

	# Shop
	def OpenShopDialog(self, vid):
		self.wndInventory.Show()
		self.wndInventory.SetTop()
		self.dlgShop.Open(vid)
		self.dlgShop.SetTop()

	def CloseShopDialog(self):
		self.dlgShop.Close()

	def RefreshShopDialog(self):
		self.dlgShop.Refresh()

	## Quest
	def OpenCharacterWindowQuestPage(self):
		self.wndCharacter.Show()
		self.wndCharacter.SetState("QUEST")

	def OpenQuestWindow(self, skin, idx):

		wnds = ()

		q = uiQuest.QuestDialog(skin, idx)
		q.SetWindowName("QuestWindow" + str(idx))
		q.Show()
		if skin:
			q.Lock()
			wnds = self.__HideWindows()

			# UNKNOWN_UPDATE
			q.AddOnDoneEvent(lambda tmp_self, args=wnds: self.__ShowWindows(args))
			# END_OF_UNKNOWN_UPDATE

		if skin:
			q.AddOnCloseEvent(q.Unlock)
		q.AddOnCloseEvent(lambda key = self.wndQuestWindowNewKey:ui.__mem_func__(self.RemoveQuestDialog)(key))
		self.wndQuestWindow[self.wndQuestWindowNewKey] = q

		self.wndQuestWindowNewKey = self.wndQuestWindowNewKey + 1

		# END_OF_UNKNOWN_UPDATE
		
	def RemoveQuestDialog(self, key):
		del self.wndQuestWindow[key]

	## Exchange
	def StartExchange(self):
		self.dlgExchange.OpenDialog()
		self.dlgExchange.Refresh()

	def EndExchange(self):
		self.dlgExchange.CloseDialog()

	def RefreshExchange(self):
		self.dlgExchange.Refresh()

	## Party
	def AddPartyMember(self, pid, name):
		self.wndParty.AddPartyMember(pid, name)

		self.__ArrangeQuestButton()

	def UpdatePartyMemberInfo(self, pid):
		self.wndParty.UpdatePartyMemberInfo(pid)

	def RemovePartyMember(self, pid):
		self.wndParty.RemovePartyMember(pid)

		## Quest position adjustment
		self.__ArrangeQuestButton()

	def LinkPartyMember(self, pid, vid):
		self.wndParty.LinkPartyMember(pid, vid)

	def UnlinkPartyMember(self, pid):
		self.wndParty.UnlinkPartyMember(pid)

	def UnlinkAllPartyMember(self):
		self.wndParty.UnlinkAllPartyMember()

	def ExitParty(self):
		self.wndParty.ExitParty()

		## Quest position adjustment
		self.__ArrangeQuestButton()

	def PartyHealReady(self):
		self.wndParty.PartyHealReady()

	def ChangePartyParameter(self, distributionMode):
		self.wndParty.ChangePartyParameter(distributionMode)

	## Safebox
	def AskSafeboxPassword(self):
		if self.wndSafebox.IsShow():
			return

		# SAFEBOX_PASSWORD
		self.dlgPassword.SetTitle(localeInfo.PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/safebox_password ")
		# END_OF_SAFEBOX_PASSWORD

		self.dlgPassword.ShowDialog()

	def OpenSafeboxWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndSafebox.ShowWindow(size)

	def RefreshSafeboxMoney(self):
		self.wndSafebox.RefreshSafeboxMoney()

	def CommandCloseSafebox(self):
		self.wndSafebox.CommandCloseSafebox()

	# ITEM_MALL
	def AskMallPassword(self):
		if self.wndMall.IsShow():
			return
		self.dlgPassword.SetTitle(localeInfo.MALL_PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/mall_password ")
		self.dlgPassword.ShowDialog()

	def OpenMallWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndMall.ShowWindow(size)

	def CommandCloseMall(self):
		self.wndMall.CommandCloseMall()
	# END_OF_ITEM_MALL

	## Guild
	def OnStartGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnStartGuildWar(guildSelf, guildOpp)

		guildWarScoreBoard = uiGuild.GuildWarScoreBoard()
		guildWarScoreBoard.Open(guildSelf, guildOpp)
		guildWarScoreBoard.Show()
		self.guildScoreBoardDict[uiGuild.GetGVGKey(guildSelf, guildOpp)] = guildWarScoreBoard

	def OnEndGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnEndGuildWar(guildSelf, guildOpp)

		key = uiGuild.GetGVGKey(guildSelf, guildOpp)

		if key not in self.guildScoreBoardDict:
			return

		self.guildScoreBoardDict[key].Destroy()
		del self.guildScoreBoardDict[key]

	# GUILDWAR_MEMBER_COUNT
	def UpdateMemberCount(self, gulidID1, memberCount1, guildID2, memberCount2):
		key = uiGuild.GetGVGKey(gulidID1, guildID2)

		if key not in self.guildScoreBoardDict:
			return

		self.guildScoreBoardDict[key].UpdateMemberCount(gulidID1, memberCount1, guildID2, memberCount2)
	# END_OF_GUILDWAR_MEMBER_COUNT

	def OnRecvGuildWarPoint(self, gainGuildID, opponentGuildID, point):
		key = uiGuild.GetGVGKey(gainGuildID, opponentGuildID)
		if key not in self.guildScoreBoardDict:
			return

		guildBoard = self.guildScoreBoardDict[key]
		guildBoard.SetScore(gainGuildID, opponentGuildID, point)

	## PK Mode
	def OnChangePKMode(self):
		self.wndCharacter.RefreshAlignment()
		self.dlgSystem.OnChangePKMode()

	## Refine
	def OpenRefineDialog(self, targetItemPos, nextGradeItemVnum, cost, prob, type):
		self.dlgRefineNew.Open(targetItemPos, nextGradeItemVnum, cost, prob, type)

	def AppendMaterialToRefineDialog(self, vnum, count):
		self.dlgRefineNew.AppendMaterial(vnum, count)

	if getattr(app, "ENABLE_REFINE_RENEWAL", 0):
		def CheckRefineDialog(self, isFail):
			self.dlgRefineNew.CheckRefine(isFail)

	## Show & Hide
	def ShowDefaultWindows(self):
		self.wndTaskBar.Show()
		self.wndMiniMap.Show()
		self.wndMiniMap.ShowMiniMap()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()

	def ShowAllWindows(self):
		self.wndTaskBar.Show()
		self.wndCharacter.Show()
		self.wndInventory.Show()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Show()
			self.wndDragonSoulRefine.Show()
		self.wndChat.Show()
		self.wndMiniMap.Show()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Show()
			self.wndExpandedTaskBar.SetTop()

	def HideAllWindows(self):
		if self.wndTaskBar:
			self.wndTaskBar.Hide()
		
		if self.wndEnergyBar:
			self.wndEnergyBar.Hide()

		if self.wndCharacter:
			if getattr(app, "ENABLE_DETAILS_UI", 0):
				self.wndCharacter.Close()
			else:
				self.wndCharacter.Hide()

		if self.wndInventory:
			self.wndInventory.Hide()
			
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Hide()
			self.wndDragonSoulRefine.Hide()

		if self.wndChat:
			self.wndChat.Hide()

		if self.wndMiniMap:
			self.wndMiniMap.Hide()

		if self.wndMessenger:
			self.wndMessenger.Hide()

		if self.wndGuild:
			self.wndGuild.Hide()
			
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Hide()
 

	def ShowMouseImage(self):
		self.wndTaskBar.ShowMouseImage()

	def HideMouseImage(self):
		self.wndTaskBar.HideMouseImage()

	def ToggleChat(self):
		if True == self.wndChat.IsEditMode():
			self.wndChat.CloseChat()
		else:
			# Chat input disabled when webpage is open
			if self.wndWeb and self.wndWeb.IsShow():
				pass
			else:
				self.wndChat.OpenChat()

	def IsOpenChat(self):
		return self.wndChat.IsEditMode()

	def SetChatFocus(self):
		self.wndChat.SetChatFocus()

	def OpenRestartDialog(self):
		self.dlgRestart.OpenDialog()
		self.dlgRestart.SetTop()

	def CloseRestartDialog(self):
		self.dlgRestart.Close()

	def ToggleSystemDialog(self):
		if False == self.dlgSystem.IsShow():
			self.dlgSystem.OpenDialog()
			self.dlgSystem.SetTop()
		else:
			self.dlgSystem.Close()

	def OpenSystemDialog(self):
		self.dlgSystem.OpenDialog()
		self.dlgSystem.SetTop()

	def ToggleAntiExpDialog(self):
		import net
		net.SendChatPacket("/anti_exp")

	def openSkillChoose(self, raceNum):
		if not hasattr(self, "wndSkillChoose") or self.wndSkillChoose is None:
			import uiskillchoose
			self.wndSkillChoose = uiskillchoose.SkillChoose()
		self.wndSkillChoose.Open(raceNum)

	def ToggleMessenger(self):
		if self.wndMessenger.IsShow():
			self.wndMessenger.Hide()
		else:
			self.wndMessenger.SetTop()
			self.wndMessenger.Show()

	def ToggleMiniMap(self):
		if app.IsPressed(app.DIK_LSHIFT) or app.IsPressed(app.DIK_RSHIFT):
			if False == self.wndMiniMap.isShowMiniMap():
				self.wndMiniMap.ShowMiniMap()
				self.wndMiniMap.SetTop()
			else:
				self.wndMiniMap.HideMiniMap()

		else:
			self.wndMiniMap.ToggleAtlasWindow()

	def PressMKey(self):
		if app.IsPressed(app.DIK_LALT) or app.IsPressed(app.DIK_RALT):
			self.ToggleMessenger()

		else:
			self.ToggleMiniMap()

	def SetMapName(self, mapName):
		self.wndMiniMap.SetMapName(mapName)

	def MiniMapScaleUp(self):
		self.wndMiniMap.ScaleUp()

	def MiniMapScaleDown(self):
		self.wndMiniMap.ScaleDown()

	def ToggleCharacterWindow(self, state):
		if False == player.IsObserverMode():
			if False == self.wndCharacter.IsShow():
				self.OpenCharacterWindowWithState(state)
			else:
				if state == self.wndCharacter.GetState():
					self.wndCharacter.OverOutItem()
					if getattr(app, "ENABLE_DETAILS_UI", 0):
						self.wndCharacter.Close()
					else:
						self.wndCharacter.Hide()
				else:
					self.wndCharacter.SetState(state)

	def OpenCharacterWindowWithState(self, state):
		if False == player.IsObserverMode():
			self.wndCharacter.SetState(state)
			self.wndCharacter.Show()
			self.wndCharacter.SetTop()

	def ToggleCharacterWindowStatusPage(self):
		self.ToggleCharacterWindow("STATUS")

	def ToggleInventoryWindow(self):
		if False == player.IsObserverMode():
			if False == self.wndInventory.IsShow():
				self.wndInventory.Show()
				self.wndInventory.SetTop()
				if getattr(constInfo, "K_INVENTORY_OPEN_WITH_NORMAL", 1) and getattr(self, "wndExtendedInventory", None):
					ix, iy = self.wndInventory.GetGlobalPosition()
					self.wndExtendedInventory.SetPosition(max(0, ix - 178), iy)
					self.wndExtendedInventory.Show()
					self.wndExtendedInventory.SetTop()
			else:
				self.wndInventory.OverOutItem()
				self.wndInventory.Close()
				if getattr(constInfo, "K_INVENTORY_OPEN_WITH_NORMAL", 1) and getattr(self, "wndExtendedInventory", None) and self.wndExtendedInventory.IsShow():
					self.wndExtendedInventory.Close()

	def ToggleExtendedInventoryWindow(self):
		if not getattr(app, "WJ_SPLIT_INVENTORY_SYSTEM", 0):
			return
		if False == player.IsObserverMode() and getattr(self, "wndExtendedInventory", None):
			if False == self.wndExtendedInventory.IsShow():
				self.wndExtendedInventory.Show()
				self.wndExtendedInventory.SetTop()
			else:
				self.wndExtendedInventory.Close()
	
	def ToggleExpandedButton(self):
		if False == player.IsObserverMode():
			if False == self.wndExpandedTaskBar.IsShow():
				self.wndExpandedTaskBar.Show()
				self.wndExpandedTaskBar.SetTop()
			else:
				self.wndExpandedTaskBar.Close()
	
	# Dragon soul
	def DragonSoulActivate(self, deck):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.ActivateDragonSoulByExtern(deck)
			if self.wndInventory:
				self.wndInventory.SetDragonSoulActiveEffect(True)

	def DragonSoulDeactivate(self):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.DeactivateDragonSoul()
			if self.wndInventory:
				self.wndInventory.SetDragonSoulActiveEffect(False)

	def Highligt_Item(self, inven_type, inven_pos):
		if player.DRAGON_SOUL_INVENTORY == inven_type:
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				self.wndDragonSoul.HighlightSlot(inven_pos)

	def DragonSoulGiveQuilification(self):
		self.DRAGON_SOUL_IS_QUALIFIED = True
		self.wndExpandedTaskBar.SetToolTipText(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, uiScriptLocale.TASKBAR_DRAGON_SOUL)

	def ToggleDragonSoulWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED:
						self.wndDragonSoul.Show()
					else:
						try:
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
						except:
							self.wndPopupDialog = uiCommon.PopupDialog()
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
				else:
					self.wndDragonSoul.Close()
		
	def ToggleDragonSoulWindowWithNoInfo(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED:
						self.wndDragonSoul.Show()
				else:
					self.wndDragonSoul.Close()
				
	def FailDragonSoulRefine(self, reason, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineFail(reason, inven_type, inven_pos)
 
	def SucceedDragonSoulRefine(self, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineSucceed(inven_type, inven_pos)
 
	def OpenDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Show()
					if None != self.wndDragonSoul:
						if False == self.wndDragonSoul.IsShow():
							self.wndDragonSoul.Show()

	def CloseDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Close()

	# Dragon soul end
	
	def ToggleGuildWindow(self):
		if not self.wndGuild.IsShow():
			if self.wndGuild.CanOpen():
				self.wndGuild.Open()
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GUILD_YOU_DO_NOT_JOIN)
		else:
			self.wndGuild.OverOutItem()
			self.wndGuild.Hide()

	def ToggleChatLogWindow(self):
		if self.wndChatLog.IsShow():
			self.wndChatLog.Hide()
		else:
			self.wndChatLog.Show()

	def ToggleSwitchbotWindow(self):
		if not getattr(app, "ENABLE_SWITCHBOT", 0) or not self.wndSwitchbot:
			return
		if self.wndSwitchbot.IsShow():
			self.wndSwitchbot.Close()
		else:
			self.wndSwitchbot.Open()

	def RefreshSwitchbotWindow(self):
		if getattr(app, "ENABLE_SWITCHBOT", 0) and self.wndSwitchbot and self.wndSwitchbot.IsShow():
			self.wndSwitchbot.RefreshSwitchbotWindow()

	def RefreshSwitchbotItem(self, slot):
		if getattr(app, "ENABLE_SWITCHBOT", 0) and self.wndSwitchbot and self.wndSwitchbot.IsShow():
			self.wndSwitchbot.RefreshSwitchbotItem(slot)

	def CheckGameButton(self):
		if self.wndGameButton:
			self.wndGameButton.CheckGameButton()

	def __OnClickStatusPlusButton(self):
		self.ToggleCharacterWindow("STATUS")

	def __OnClickSkillPlusButton(self):
		self.ToggleCharacterWindow("SKILL")

	def __OnClickQuestButton(self):
		self.ToggleCharacterWindow("QUEST")

	def __OnClickHelpButton(self):
		player.SetPlayTime(1)
		self.CheckGameButton()
		self.OpenHelpWindow()

	def __OnClickBuildButton(self):
		self.BUILD_OpenWindow()

	def OpenHelpWindow(self):
		self.wndUICurtain.Show()
		self.wndHelp.Open()

	def CloseHelpWindow(self):
		self.wndUICurtain.Hide()
		self.wndHelp.Close()

	def OpenWebWindow(self, url):
		self.wndWeb.Open(url)

		# Close chat when opening webpage
		self.wndChat.CloseChat()

	# show GIFT
	def ShowGift(self):
		self.wndTaskBar.ShowGift()
	    	
	def CloseWbWindow(self):
		self.wndWeb.Close()

	def OpenCubeWindow(self):
		self.wndCube.Open()

		if FALSE == self.wndInventory.IsShow():
			self.wndInventory.Show()

	def CloseCubeWindow(self):
		self.wndCube.Close()

	def FailedCubeWork(self):
		self.wndCube.Refresh()

	def SucceedCubeWork(self, itemVnum, count):
		self.wndCube.Refresh()

	def __HideWindows(self):
		hideWindows = self.wndTaskBar,\
						self.wndCharacter,\
						self.wndInventory,\
						self.wndMiniMap,\
						self.wndGuild,\
						self.wndMessenger,\
						self.wndChat,\
						self.wndParty,\
						self.wndGameButton,

		if self.wndEnergyBar:
			hideWindows += self.wndEnergyBar,
 			
		if self.wndExpandedTaskBar:
			hideWindows += self.wndExpandedTaskBar,
 			
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			hideWindows += self.wndDragonSoul,\
						self.wndDragonSoulRefine,
		if getattr(app, "ENABLE_SWITCHBOT", 0) and self.wndSwitchbot:
			hideWindows += self.wndSwitchbot,
		if getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
			if self.wndIkashopBusiness:
				hideWindows += self.wndIkashopBusiness,
			if self.wndIkashopSearchShop:
				hideWindows += self.wndIkashopSearchShop,
			if getattr(app, "EXTEND_IKASHOP_ULTIMATE", 0) and self.wndIkashopShopSkin:
				hideWindows += self.wndIkashopShopSkin,
		if getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0) and self.wndPortableBio:
			hideWindows += self.wndPortableBio,

		hideWindows = [x for x in hideWindows if x.IsShow()]

		list([x.Hide() for x in hideWindows])

		import sys

		# MR-11: Suppress quest button when quest dialog is open to prevent quest button flashing
		self.questButtonSuppressed = True
		# MR-11: -- END OF -- Suppress quest button when quest dialog is open to prevent quest button flashing

		self.HideAllQuestButton()
		self.HideAllWhisperButton()

		if self.wndChat.IsEditMode():
			self.wndChat.CloseChat()

		return hideWindows

	if getattr(app, "ENABLE_IKASHOP_RENEWAL", 0):
		def ToggleIkashopBusinessBoard(self):
			if self.wndIkashopBusiness:
				self.wndIkashopBusiness.Toggle()

		def ToggleIkashopSearchShopBoard(self, premium = None):
			if self.wndIkashopSearchShop:
				if premium is True:
					self.wndIkashopSearchShop.ActiveSortByPriceFeature()
					if not self.wndIkashopSearchShop.IsShow():
						self.wndIkashopSearchShop.Open()
					return
				elif premium is False:
					self.wndIkashopSearchShop.DeactiveSortByPriceFeature()
					if not self.wndIkashopSearchShop.IsShow():
						self.wndIkashopSearchShop.Open()
					return
				self.wndIkashopSearchShop.Toggle()

	if getattr(app, "ENABLE_PORTABLE_BIOLOGIST", 0):
		def TogglePortableBioWindow(self):
			import net
			if False == player.IsObserverMode() and self.wndPortableBio:
				if False == self.wndPortableBio.IsShow():
					if self.wndPortableBio.GetIndex() == -1:
						net.SendBiologistInitPacket()
					else:
						self.wndPortableBio.Open()
				else:
					self.wndPortableBio.Close()

		def PortableBioLoadRequest(self, index, itemVnum, deliveredCount, itemCount, itemTime, isChoose, rewards):
			if self.wndPortableBio:
				self.wndPortableBio.OnLoadRequest(index, itemVnum, deliveredCount, itemCount, itemTime, isChoose, rewards)

		def PortableBioForceClose(self):
			if self.wndPortableBio:
				self.wndPortableBio.ForceClose()

	def ToggleAutoShoutWindow(self):
		if not hasattr(self, "wndAutoShout") or self.wndAutoShout is None:
			import uiShout
			self.wndAutoShout = uiShout.ShoutManager()
		self.wndAutoShout.Toggle()

	def __ShowWindows(self, wnds):
		import sys

		list([x.Show() for x in wnds])

		# MR-11: Suppress quest button when quest dialog is open to prevent quest button flashing
		self.questButtonSuppressed = False
		# MR-11: -- END OF -- Suppress quest button when quest dialog is open to prevent quest button flashing

		global IsQBHide

		if not IsQBHide:
			self.ShowAllQuestButton()
		else:
			self.HideAllQuestButton()

		self.ShowAllWhisperButton()

	def BINARY_OpenAtlasWindow(self):
		if self.wndMiniMap:
			self.wndMiniMap.ShowAtlas()

	def BINARY_SetObserverMode(self, flag):
		self.wndGameButton.SetObserverMode(flag)

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def BINARY_OpenSelectItemWindow(self):
		self.wndItemSelect.Open()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

	#####################################################################################
	### Private Shop ###

	def OpenPrivateShopInputNameDialog(self):
		#if player.IsInSafeArea():
		#	chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.CANNOT_OPEN_PRIVATE_SHOP_IN_SAFE_AREA)
		#	return

		inputDialog = uiCommon.InputDialog()
		inputDialog.SetTitle(localeInfo.PRIVATE_SHOP_INPUT_NAME_DIALOG_TITLE)
		inputDialog.SetMaxLength(32)
		inputDialog.SetAcceptEvent(ui.__mem_func__(self.OpenPrivateShopBuilder))
		inputDialog.SetCancelEvent(ui.__mem_func__(self.ClosePrivateShopInputNameDialog))
		inputDialog.Open()
		self.inputDialog = inputDialog

	def ClosePrivateShopInputNameDialog(self):
		self.inputDialog = None
		return True

	def OpenPrivateShopBuilder(self):

		if not self.inputDialog:
			return True

		if not len(self.inputDialog.GetText()):
			return True

		self.privateShopBuilder.Open(self.inputDialog.GetText())
		self.ClosePrivateShopInputNameDialog()
		return True

	def AppearPrivateShop(self, vid, text):

		board = uiPrivateShopBuilder.PrivateShopAdvertisementBoard()
		board.Open(vid, text)

		self.privateShopAdvertisementBoardDict[vid] = board

	def DisappearPrivateShop(self, vid):

		if vid not in self.privateShopAdvertisementBoardDict:
			return

		del self.privateShopAdvertisementBoardDict[vid]
		uiPrivateShopBuilder.DeleteADBoard(vid)

	#####################################################################################
	### Equipment ###

	def OpenEquipmentDialog(self, vid):
		dlg = uiEquipmentDialog.EquipmentDialog()
		dlg.SetItemToolTip(self.tooltipItem)
		dlg.SetCloseEvent(ui.__mem_func__(self.CloseEquipmentDialog))
		dlg.Open(vid)

		self.equipmentDialogDict[vid] = dlg

	def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogItem(slotIndex, vnum, count)

	def SetEquipmentDialogSocket(self, vid, slotIndex, socketIndex, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogSocket(slotIndex, socketIndex, value)

	def SetEquipmentDialogAttr(self, vid, slotIndex, attrIndex, type, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogAttr(slotIndex, attrIndex, type, value)

	def CloseEquipmentDialog(self, vid):
		if not vid in self.equipmentDialogDict:
			return
		del self.equipmentDialogDict[vid]

	#####################################################################################

	#####################################################################################
	### Quest ###	
	def BINARY_ClearQuest(self, index):
		btn = self.__FindQuestButton(index)

		if 0 != btn:
			self.__DestroyQuestButton(btn)		
	
	def RecvQuest(self, index, name):
		# QUEST_LETTER_IMAGE
		self.BINARY_RecvQuest(index, name, "file", localeInfo.GetLetterImageName())
		# END_OF_QUEST_LETTER_IMAGE

	def BINARY_RecvQuest(self, index, name, iconType, iconName):

		btn = self.__FindQuestButton(index)
		if 0 != btn:
			self.__DestroyQuestButton(btn)

		btn = uiWhisper.WhisperButton()

		# QUEST_LETTER_IMAGE
		## Quest image replacement
		import item

		# MR-7: Fix quest letter icon flashing
		if "item" == iconType:
			item.SelectItem(int(iconName))
			buttonImageFileName = item.GetIconImageFileName()
		else:
			buttonImageFileName = iconName

		if "highlight" == iconType:
			btn.SetUpVisual("locale/ymir_ui/highlighted_quest.tga")
			btn.SetOverVisual("locale/ymir_ui/highlighted_quest_r.tga")
			btn.SetDownVisual("locale/ymir_ui/highlighted_quest_r.tga")
		else:
			btn.SetUpVisual(localeInfo.GetLetterCloseImageName())
			btn.SetOverVisual(localeInfo.GetLetterOpenImageName())
			btn.SetDownVisual(localeInfo.GetLetterOpenImageName())

			btn.Flash()
		# MR-7: -- END OF -- Fix quest letter icon flashing
		# END_OF_QUEST_LETTER_IMAGE

		if app.IsRTL():
			btn.SetToolTipText(name, 0, 35)
			btn.ToolTipText.SetHorizontalAlignCenter()
		else:
			btn.SetToolTipText(name, -20, 35)
			btn.ToolTipText.SetHorizontalAlignLeft()

		btn.SetEvent(ui.__mem_func__(self.__StartQuest), btn)

		# MR-1: Hide quest button when quest dialog is open to prevent quest button flashing
		if IsQBHide or self.questButtonSuppressed:
			btn.Hide()
		else:
			btn.Show()
		# MR-1: -- END OF -- Hide quest button when quest dialog is open to prevent quest button flashing

		btn.index = index
		btn.name = name

		self.questButtonList.insert(0, btn)
		self.__ArrangeQuestButton()
		if self.wndCharacter and self.wndCharacter.isLoaded:
			self.wndCharacter.RefreshQuest()

		#chat.AppendChat(chat.CHAT_TYPE_NOTICE, localeInfo.QUEST_APPEND)

	def __ArrangeQuestButton(self):
		global IsQBHide
		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()

		if self.wndParty.IsShow():
			xPos = 100 + 30
		else:
			xPos = 20

		if app.IsRTL():
			xPos = xPos + 15

		yPos = 170 * screenHeight // 600

		if getattr(app, "ENABLE_QUEST_RENEWAL", 0):
			for btn in self.questButtonList:
				btn.Hide()
			if not getattr(self, "questSummaryBtn", None):
				sbtn = uiWhisper.WhisperButton()
				sbtn.SetUpVisual(localeInfo.GetLetterCloseImageName())
				sbtn.SetOverVisual(localeInfo.GetLetterOpenImageName())
				sbtn.SetDownVisual(localeInfo.GetLetterOpenImageName())
				sbtn.SetEvent(ui.__mem_func__(self.__OnClickQuestSummaryButton))
				self.questSummaryBtn = sbtn
			totalCount = len(self.questButtonList)
			try:
				import quest
				qc = quest.GetQuestCount()
				if qc > totalCount:
					totalCount = qc
			except Exception:
				pass
			self.questSummaryBtn.SetPosition(xPos, yPos)
			self.questSummaryBtn.SetToolTipText(str(totalCount), 0, 35)
			if self.questSummaryBtn.ToolTipText:
				self.questSummaryBtn.ToolTipText.SetHorizontalAlignCenter()
			if IsQBHide or self.questButtonSuppressed or totalCount <= 0:
				self.questSummaryBtn.Hide()
			else:
				self.questSummaryBtn.Show()
			return

		yCount = (screenHeight - 330) // 63
		count = 0

		for btn in self.questButtonList:
			btn.SetPosition(xPos + (int(count // yCount) * 100), yPos + (count % yCount * 63))
			count += 1
			if IsQBHide or self.questButtonSuppressed:
				btn.Hide()
			else:
				btn.Show()

	def __OnClickQuestSummaryButton(self):
		if self.wndCharacter:
			self.wndCharacter.Show()
			self.wndCharacter.SetState("QUEST")
			self.wndCharacter.SetTop()

	def __StartQuest(self, btn):
		event.QuestButtonClick(btn.index)
		self.__DestroyQuestButton(btn)

	def __FindQuestButton(self, index):
		for btn in self.questButtonList:
			if btn.index == index:
				return btn

		return 0

	def __DestroyQuestButton(self, btn):
		btn.SetEvent(0)
		self.questButtonList.remove(btn)
		self.__ArrangeQuestButton()
		if self.wndCharacter and self.wndCharacter.isLoaded:
			self.wndCharacter.RefreshQuest()

	def HideAllQuestButton(self):
		for btn in self.questButtonList:
			btn.Hide()
		if getattr(self, "questSummaryBtn", None):
			self.questSummaryBtn.Hide()

	def ShowAllQuestButton(self):
		if getattr(app, "ENABLE_QUEST_RENEWAL", 0):
			self.__ArrangeQuestButton()
		else:
			for btn in self.questButtonList:
				btn.Show()
			self.__ArrangeQuestButton()
		if self.wndCharacter and self.wndCharacter.isLoaded:
			self.wndCharacter.RefreshQuest()
	#####################################################################################

	#####################################################################################
	### Whisper ###

	def __InitWhisper(self):
		chat.InitWhisper(self)

	## Opens unnamed whisper dialog when "Send Message" is clicked in chat window
	## Managed separately from WhisperDialogDict because it has no name
	def OpenWhisperDialogWithoutTarget(self):
		if not self.dlgWhisperWithoutTarget:
			dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
			dlgWhisper.BindInterface(self)
			dlgWhisper.LoadDialog()
			dlgWhisper.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)
			dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
			dlgWhisper.Show()
			self.dlgWhisperWithoutTarget = dlgWhisper

			self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		else:
			self.dlgWhisperWithoutTarget.SetTop()
			self.dlgWhisperWithoutTarget.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)

	## Adds window to WhisperDialogDict when name is determined in unnamed dialog
	def RegisterTemporaryWhisperDialog(self, name):
		if not self.dlgWhisperWithoutTarget:
			return

		btn = self.__FindWhisperButton(name)
		if 0 != btn:
			self.__DestroyWhisperButton(btn)

		elif name in self.whisperDialogDict:
			oldDialog = self.whisperDialogDict[name]
			oldDialog.Destroy()
			del self.whisperDialogDict[name]

		self.whisperDialogDict[name] = self.dlgWhisperWithoutTarget
		self.dlgWhisperWithoutTarget.OpenWithTarget(name)
		self.dlgWhisperWithoutTarget = None
		self.__CheckGameMaster(name)

	## Opens whisper window directly with name when "1:1 Chat" is clicked in character menu
	def OpenWhisperDialog(self, name):
		if name not in self.whisperDialogDict:
			dlg = self.__MakeWhisperDialog(name)
			dlg.OpenWithTarget(name)
			dlg.chatLine.SetFocus()
			dlg.Show()

			self.__CheckGameMaster(name)
			btn = self.__FindWhisperButton(name)
			if 0 != btn:
				self.__DestroyWhisperButton(btn)

	## Shows button when receiving message from another character
	def RecvWhisper(self, name):
		if name not in self.whisperDialogDict:
			btn = self.__FindWhisperButton(name)
			if 0 == btn:
				btn = self.__MakeWhisperButton(name)
				btn.Flash()

				chat.AppendChat(chat.CHAT_TYPE_NOTICE, localeInfo.RECEIVE_MESSAGE % (name))

			else:
				btn.Flash()
		elif self.IsGameMasterName(name):
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def MakeWhisperButton(self, name):
		self.__MakeWhisperButton(name)

	def OpenWheelofFortune(self, whellDesign = 0):
		if self.wndWheelofFortune is None:
			self.wndWheelofFortune = uiwheeloffortune.WheelofFortune()
		if self.wndWheelofFortune.IsShow():
			self.wndWheelofFortune.Close()
		else:
			self.wndWheelofFortune.Open(whellDesign)
	def SetWhellData(self, rewardIdx, cmd):
		if self.wndWheelofFortune:
			self.wndWheelofFortune.SetWhellData(int(rewardIdx), cmd)
	def ShowWhellReward(self, itemVnum, itemCount):
		if self.wndWheelofFortune:
			self.wndWheelofFortune.ShowWhellReward(int(itemVnum), int(itemCount))
	def SetLoadWhellData(self, designIdx, itemData):
		if self.wndWheelofFortune:
			self.wndWheelofFortune.SetLoadWhellData(int(designIdx), itemData)
	def SetWhellDragonCoin(self, coin):
		if self.wndWheelofFortune:
			self.wndWheelofFortune.SetWhellDragonCoin(int(coin))
	def SetWhellStatus(self, status):
		if self.wndWheelofFortune is None:
			self.wndWheelofFortune = uiwheeloffortune.WheelofFortune()
		self.wndWheelofFortune.SetStatus(int(status))

	## Opens window when button is clicked
	def ShowWhisperDialog(self, btn):
		try:
			self.__MakeWhisperDialog(btn.name)
			dlgWhisper = self.whisperDialogDict[btn.name]
			dlgWhisper.OpenWithTarget(btn.name)
			dlgWhisper.Show()
			self.__CheckGameMaster(btn.name)
		except:
			import dbg
			dbg.TraceError("interface.ShowWhisperDialog - Failed to find key")

		## Reset button
		self.__DestroyWhisperButton(btn)

	## Called when minimize command is executed in WhisperDialog window
	## Minimizes the window
	def MinimizeWhisperDialog(self, name):

		if 0 != name:
			self.__MakeWhisperButton(name)

		self.CloseWhisperDialog(name)

	## Called when close command is executed in WhisperDialog window
	## Destroys the window
	def CloseWhisperDialog(self, name):

		if 0 == name:

			if self.dlgWhisperWithoutTarget:
				self.dlgWhisperWithoutTarget.Destroy()
				self.dlgWhisperWithoutTarget = None

			return

		try:
			dlgWhisper = self.whisperDialogDict[name]
			dlgWhisper.Destroy()
			del self.whisperDialogDict[name]
		except:
			import dbg
			dbg.TraceError("interface.CloseWhisperDialog - Failed to find key")

	## Rearranges buttons when button count changes
	def __ArrangeWhisperButton(self):
		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()
	
		xPos = screenWidth - 70
		yPos = 170 * screenHeight // 600
		yCount = (screenHeight - 330) // 63
		#yCount = (screenHeight - 285) // 63

		count = 0

		for button in self.whisperButtonList:
			button.SetPosition(xPos + (int(count // yCount) * -50), yPos + (count % yCount * 63))

			count += 1

	## Finds and returns Whisper button by name
	## Buttons are not stored in dictionary because sorting would lose order
	## This prevents tooltips from being covered by other buttons
	def __FindWhisperButton(self, name):
		for button in self.whisperButtonList:
			if button.name == name:
				return button

		return 0

	## Creates window
	def __MakeWhisperDialog(self, name):
		dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
		dlgWhisper.BindInterface(self)
		dlgWhisper.LoadDialog()
		dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
		self.whisperDialogDict[name] = dlgWhisper

		self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		return dlgWhisper

	## Creates button
	def __MakeWhisperButton(self, name):
		whisperButton = uiWhisper.WhisperButton()
		whisperButton.SetUpVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetOverVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetDownVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		if self.IsGameMasterName(name):
			whisperButton.SetToolTipTextWithColor(name, 0xffffa200)
		else:
			whisperButton.SetToolTipText(name)
		whisperButton.ToolTipText.SetHorizontalAlignCenter()
		whisperButton.SetEvent(ui.__mem_func__(self.ShowWhisperDialog), whisperButton)
		whisperButton.Show()
		whisperButton.name = name

		self.whisperButtonList.insert(0, whisperButton)
		self.__ArrangeWhisperButton()

		return whisperButton

	def __DestroyWhisperButton(self, button):
		button.SetEvent(0)
		self.whisperButtonList.remove(button)
		self.__ArrangeWhisperButton()

	def HideAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Hide()

	def ShowAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Show()

	def __CheckGameMaster(self, name):
		if name not in self.listGMName:
			return
		if name in self.whisperDialogDict:
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def RegisterGameMasterName(self, name):
		if name in self.listGMName:
			return
		self.listGMName[name] = "GM"

	def IsGameMasterName(self, name):
		if name in self.listGMName:
			return True
		else:
			return False

	#####################################################################################

	#####################################################################################
	### Guild Building ###

	def BUILD_OpenWindow(self):
		self.wndGuildBuilding = uiGuild.BuildGuildBuildingWindow()
		self.wndGuildBuilding.Open()
		self.wndGuildBuilding.wnds = self.__HideWindows()
		self.wndGuildBuilding.SetCloseEvent(ui.__mem_func__(self.BUILD_CloseWindow))

	def BUILD_CloseWindow(self):
		self.__ShowWindows(self.wndGuildBuilding.wnds)
		self.wndGuildBuilding = None

	def BUILD_OnUpdate(self):
		if not self.wndGuildBuilding:
			return

		if self.wndGuildBuilding.IsPositioningMode():
			import background
			x, y, z = background.GetPickingPoint()
			self.wndGuildBuilding.SetBuildingPosition(x, y, z)

	def BUILD_OnMouseLeftButtonDown(self):
		if not self.wndGuildBuilding:
			return

		# GUILD_BUILDING
		if self.wndGuildBuilding.IsPositioningMode():
			self.wndGuildBuilding.SettleCurrentPosition()
			return True
		elif self.wndGuildBuilding.IsPreviewMode():
			pass
		else:
			return True
		# END_OF_GUILD_BUILDING
		return False

	def BUILD_OnMouseLeftButtonUp(self):
		if not self.wndGuildBuilding:
			return

		if not self.wndGuildBuilding.IsPreviewMode():
			return True

		return False

	def BULID_EnterGuildArea(self, areaID):
		# GUILD_BUILDING
		mainCharacterName = player.GetMainCharacterName()
		masterName = guild.GetGuildMasterName()

		if mainCharacterName != masterName:
			return

		if areaID != player.GetGuildID():
			return
		# END_OF_GUILD_BUILDING

		self.wndGameButton.ShowBuildButton()

	def BULID_ExitGuildArea(self, areaID):
		self.wndGameButton.HideBuildButton()

	if getattr(app, "ENABLE_NEW_BATTLE_PASS", 0):
		def SetBattlePassButtonVisible(self, visible):
			if self.wndBattlePassButton:
				if visible:
					self.wndBattlePassButton.Show()
				else:
					self.wndBattlePassButton.Hide()
					if self.wndBattlePass and self.wndBattlePass.IsShow():
						self.wndBattlePass.Close()

		def OpenBattlePass(self):
			if False == player.IsObserverMode() and self.wndBattlePass:
				if self.wndBattlePass.IsShow():
					self.wndBattlePass.Close()
				else:
					self.wndBattlePass.Open()

	if getattr(app, "ENABLE_REWARD_SYSTEM", 0):
		def MakeRewardWindow(self):
			if self.wndReward is None:
				self.wndReward = uireward.RewardWindow(self.tooltipItem)

		def SetRewardPlayers(self, data):
			self.MakeRewardWindow()
			self.wndReward.SetRewardPlayers(data)

		def OpenRewardWindow(self):
			self.MakeRewardWindow()
			if self.wndReward.IsShow():
				self.wndReward.Close()
			else:
				self.wndReward.Open()

	if getattr(app, "BL_67_ATTR", 0):
		def OpenAttr67AddDlg(self):
			if self.wndAttr67Add is None:
				self.wndAttr67Add = uiattr67add.Attr67AddWindow()
				self.wndAttr67Add.BindInterface(self)
			self.wndAttr67Add.Show()

	if getattr(app, "ENABLE_TREASURE_HUNT", 0):
		def __MakeTreasureIslandWindow(self):
			self.wndTreasureIsland = uitreasurehuntdungeon.TreasureIsland()
			self.wndTreasureIsland.BindInterface(self)
			self.wndTreasureIsland.Hide()

		def __MakeTreasureHuntWindow(self):
			self.wndTreasureHunt = uitreasurehunt.TreasureHuntEvent()
			self.wndTreasureHunt.BindInterface(self)
			if self.tooltipItem:
				self.wndTreasureHunt.BindTooltip(self.tooltipItem)

		def OpenTreasureHunt(self):
			if not self.wndTreasureHunt:
				self.__MakeTreasureHuntWindow()
			self.wndTreasureHunt.Open()

		def TreasureHuntProcess(self, packetType, data=None):
			if not self.wndTreasureIsland:
				self.__MakeTreasureIslandWindow()
			if packetType == uitreasurehunt.GC_MESSAGE and data:
				uitreasurehunt.TreasureHuntUtil.AppendChat(data[0], data[1], data[2] if len(data) > 2 else 0, self)
				if data[1] in (uitreasurehunt.MSG_DUNGEON_GIVEUP_1, uitreasurehunt.MSG_DUNGEON_GIVEUP_2):
					self.HideTreasureIslandUI()
			elif packetType == 1 and data:
				import constInfo
				constInfo.IS_ENABLE_TREASURE_HUNT_EVENT = (data[0] == 1)
				if not self.wndTreasureHunt:
					self.__MakeTreasureHuntWindow()
				self.wndTreasureHunt.ProcessPacket(packetType, data)
				if data[0] == 0:
					self.HideTreasureIslandUI()
			elif packetType in (3, 5) and data:
				if not self.wndTreasureHunt:
					self.__MakeTreasureHuntWindow()
				self.wndTreasureHunt.ProcessPacket(packetType, data)
			elif packetType == 2 and data and len(data) >= 10:
				import constInfo
				constInfo.IS_ENABLE_TREASURE_HUNT_EVENT = (data[0] == 1)
				if data[0] == 0:
					if self.wndTreasureHunt:
						self.wndTreasureHunt.Close()
					self.HideTreasureIslandUI()
				else:
					self.wndTreasureIsland.ProcessDungeonState(data[1], data[2], data[8], data[9], data[7])

		def HideTreasureIslandUI(self):
			if self.wndTreasureIsland:
				self.wndTreasureIsland.Hide()

	#####################################################################################

	def IsEditLineFocus(self):
		if self.ChatWindow.chatLine.IsFocus():
			return 1

		if self.ChatWindow.chatToLine.IsFocus():
			return 1

		return 0

	def EmptyFunction(self):
		pass

	if getattr(app, "ENABLE_CHEST_INFO_SYSTEM", 0):
		def AddChestDropInfo(self, chestVnum, pos_window, pos_cell, pageIndex, slotIndex, itemVnum, itemCount):
			if self.dlgChestDrop:
				self.dlgChestDrop.AddChestDropItem(int(chestVnum), int(pos_window), int(pos_cell), int(pageIndex), int(slotIndex), int(itemVnum), int(itemCount))

		def RefreshChestDropInfo(self, chestVnum):
			if self.dlgChestDrop:
				self.dlgChestDrop.RefreshItems(chestVnum)

	def UseDSSButtonEffect(self, enable):
		if self.wndInventory:
			self.wndInventory.UseDSSButtonEffect(enable)

	def RefreshVisibleCostume(self):
		if self.wndInventory:
			self.wndInventory.RefreshVisibleCostume()

	def OpenUI12zi(self, yellowmark, greenmark, yellowreward, greenreward, goldreward):
		if getattr(self, "wnd12ziReward", None):
			self.wnd12ziReward.Open(yellowmark, greenmark, yellowreward, greenreward, goldreward)

	def Refresh12ziTimer(self, currentFloor, jumpCount, limitTime, elapseTime):
		if self.wndMiniMap:
			self.wndMiniMap.Hide()
		if getattr(self, "wnd12ziTimer", None):
			self.wnd12ziTimer.Open()
			self.wnd12ziTimer.Refresh12ziTimer(currentFloor, jumpCount, limitTime, elapseTime)

	def Show12ziJumpButton(self):
		if getattr(self, "wnd12ziTimer", None):
			self.wnd12ziTimer.Show12ziJumpButton()

	def Hide12ziTimer(self):
		if getattr(self, "wnd12ziTimer", None):
			self.wnd12ziTimer.Hide()
		if self.wndMiniMap:
			self.wndMiniMap.Show()

	def SetBeadCount(self, value):
		if getattr(self, "wndBead", None):
			self.wndBead.SetBeadCount(int(value))

	def NextBeadUpdateTime(self, value):
		if getattr(self, "wndBead", None):
			self.wndBead.NextBeadUpdateTime(int(value))

if __name__ == "__main__":

	import app
	import wndMgr
	import systemSetting
	import mouseModule
	import grp
	import ui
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
			player.SetItemData(0, 27001, 10)
			player.SetItemData(1, 27004, 10)

			self.interface = Interface()
			self.interface.MakeInterface()
			self.interface.ShowDefaultWindows()
			self.interface.RefreshInventory()
			#self.interface.OpenCubeWindow()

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
