import net
import app
import ui
import uiOption

import uiSystemOption
import uiGameOption
import uiScriptLocale
import networkModule
import constInfo
import localeInfo

SYSTEM_MENU_FOR_PORTAL = False

###################################################################################################
## System
class SystemDialog(ui.ScriptWindow):

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.__Initialize()
	
	def __Initialize(self):
		self.eventOpenHelpWindow = None
		self.systemOptionDlg = None
		self.gameOptionDlg = None
		self.moveChannelDlg = None
		
		
	def LoadDialog(self):	
		if SYSTEM_MENU_FOR_PORTAL:
			self.__LoadSystemMenu_ForPortal()
		else:
			self.__LoadSystemMenu_Default()
			
	def __LoadSystemMenu_Default(self):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, "uiscript/systemdialog.py")

		try:
			self.GetChild("system_option_button").SAFE_SetEvent(self.__ClickSystemOptionButton)
		except Exception:
			pass
		self.GetChild("game_option_button").SAFE_SetEvent(self.__ClickGameOptionButton)
		self.GetChild("change_button").SAFE_SetEvent(self.__ClickChangeCharacterButton)
		self.GetChild("logout_button").SAFE_SetEvent(self.__ClickLogOutButton)
		self.GetChild("exit_button").SAFE_SetEvent(self.__ClickExitButton)
		self.GetChild("help_button").SAFE_SetEvent(self.__ClickHelpButton)
		self.GetChild("cancel_button").SAFE_SetEvent(self.Close)
		self.GetChild("mall_button").SAFE_SetEvent(self.__ClickInGameShopButton)
		if getattr(app, "ENABLE_CHANNEL_SWITCH_SYSTEM", 0):
			try:
				self.GetChild("movechannel_button").SAFE_SetEvent(self.__ClickMoveChannelButton)
			except Exception:
				pass

	def __LoadSystemMenu_ForPortal(self):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, "uiscript/systemdialog_forportal.py")

		self.GetChild("system_option_button").SAFE_SetEvent(self.__ClickSystemOptionButton)
		self.GetChild("game_option_button").SAFE_SetEvent(self.__ClickGameOptionButton)
		self.GetChild("change_button").SAFE_SetEvent(self.__ClickChangeCharacterButton)
		self.GetChild("exit_button").SAFE_SetEvent(self.__ClickExitButton)
		self.GetChild("help_button").SAFE_SetEvent(self.__ClickHelpButton)
		self.GetChild("cancel_button").SAFE_SetEvent(self.Close)
		

	def Destroy(self):
		self.ClearDictionary()
		
		if self.gameOptionDlg:
			self.gameOptionDlg.Destroy()
			
		if self.systemOptionDlg:
			self.systemOptionDlg.Destroy()

		if self.moveChannelDlg:
			self.moveChannelDlg.Close()
			self.moveChannelDlg = None
			
		self.__Initialize()

	def SetOpenHelpWindowEvent(self, event):
		self.eventOpenHelpWindow = event

	def OpenDialog(self):
		self.Show()

	def __ClickChangeCharacterButton(self):
		self.Close()

		net.ExitGame()

	def __OnClosePopupDialog(self):
		self.popup = None		

	def __ClickLogOutButton(self):
		if SYSTEM_MENU_FOR_PORTAL: 
			if app.loggined:
				self.Close()
				net.ExitApplication()
			else:
				self.Close()
				net.LogOutGame()
		else:
			self.Close()
			net.LogOutGame()


	def __ClickExitButton(self):
		self.Close()
		net.ExitApplication()
		
	def __ClickSystemOptionButton(self):
		self.Close()

		if not self.systemOptionDlg:
			self.systemOptionDlg = uiSystemOption.OptionDialog()

		self.systemOptionDlg.Show()

	def __ClickMoveChannelButton(self):
		self.Close()
		if not self.moveChannelDlg:
			self.moveChannelDlg = MoveChannelDialog()
		self.moveChannelDlg.Show()

	def __ClickGameOptionButton(self):
		self.Close()

		if not self.gameOptionDlg:
			if getattr(app, "ENABLE_ADVANCED_GAME_OPTIONS", 0):
				import uiAdvancedGameOptions
				self.gameOptionDlg = uiAdvancedGameOptions.AdvancedGameOptionsWindow()
			else:
				self.gameOptionDlg = uiGameOption.OptionDialog()

		self.gameOptionDlg.Show()

	
	def __ClickHelpButton(self):
		self.Close()

		if None != self.eventOpenHelpWindow:
			self.eventOpenHelpWindow()

	def __ClickInGameShopButton(self):
		self.Close()
		net.SendChatPacket("/in_game_mall")

	def Close(self):
		self.Hide()
		return True

	def OnBlockMode(self, mode):
		uiGameOption.blockMode = mode
		if self.gameOptionDlg:
			self.gameOptionDlg.OnBlockMode(mode)
		#self.optionDialog.OnBlockMode(mode)

	def OnChangePKMode(self):
		if self.gameOptionDlg:
			self.gameOptionDlg.OnChangePKMode()
		#self.optionDialog.OnChangePKMode()
	
	def OnPressExitKey(self):
		self.Close()
		return True

	def OnPressEscapeKey(self):
		self.Close()
		return True

class MoveChannelDialog(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.StartChannelNumber = 1
		self.ChangeChannelNumber = 1
		self.IsShowFlag = False
		self.__LoadDialog()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __LoadDialog(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/MoveChannelDialog.py")
		except Exception:
			import exception
			exception.Abort("MoveChannelDialog.__LoadDialog")

		self.ParentBoard = self.GetChild("MoveChannelBoard")
		self.ChildBoard = self.GetChild("BlackBoard")
		self.GetChild("MoveChannelTitle").SetCloseEvent(ui.__mem_func__(self.Close))

		self.ChannelList = []
		cnt = 4
		self.DlgWidth = 190
		self.BlackBoardHeight = 23 * cnt + 5 * (cnt - 1) + 13
		self.DlgHeight = self.BlackBoardHeight + 75

		self.AcceptBtn = ui.MakeButton(self.ParentBoard, 18, self.DlgHeight - 33, "", "d:/ymir work/ui/public/", "middle_button_01.sub", "middle_button_02.sub", "middle_button_03.sub")
		self.AcceptBtn.SetText("Onayla")
		self.AcceptBtn.SetEvent(ui.__mem_func__(self.AcceptButton))
		self.CloseBtn = ui.MakeButton(self.ParentBoard, self.DlgWidth - 79, self.DlgHeight - 33, "", "d:/ymir work/ui/public/", "middle_button_01.sub", "middle_button_02.sub", "middle_button_03.sub")
		self.CloseBtn.SetText("İptal")
		self.CloseBtn.SetEvent(ui.__mem_func__(self.Close))

		for i in range(cnt):
			btn = ui.MakeButton(self.ChildBoard, 8, 6 + i * 28, "", "d:/ymir work/ui/game/myshop_deco/", "select_btn_01.sub", "select_btn_02.sub", "select_btn_03.sub")
			btn.SetText("Kanal %d" % (i + 1))
			btn.SetEvent(ui.__mem_func__(self.__SelectChannel), i + 1)
			self.ChannelList.append(btn)

		self.ParentBoard.SetSize(self.DlgWidth, self.DlgHeight)
		self.ChildBoard.SetSize(self.DlgWidth - 26, self.BlackBoardHeight)
		self.SetSize(self.DlgWidth, self.DlgHeight)
		self.UpdateRect()

	def __SelectChannel(self, idx):
		if idx < 1 or idx > len(self.ChannelList):
			idx = 1
		self.ChangeChannelNumber = idx
		for btn in self.ChannelList:
			btn.SetUp()
			btn.Enable()
		self.ChannelList[idx - 1].Down()
		self.ChannelList[idx - 1].Disable()

	def AcceptButton(self):
		if self.ChangeChannelNumber == self.StartChannelNumber:
			return
		constInfo.channel_idx = self.ChangeChannelNumber
		try:
			net.SetServerInfo("Khazar2, CH%d" % self.ChangeChannelNumber)
		except Exception:
			pass
		net.SendChatPacket("/channel " + str(self.ChangeChannelNumber))
		self.Close()

	def Show(self):
		ui.ScriptWindow.Show(self)
		curCh = getattr(constInfo, "channel_idx", 1)
		try:
			info = net.GetServerInfo()
			import re
			m = re.search(r"CH\s*(\d+)", info, re.IGNORECASE)
			if m:
				curCh = int(m.group(1))
				constInfo.channel_idx = curCh
		except Exception:
			pass
		self.StartChannelNumber = curCh
		self.__SelectChannel(self.StartChannelNumber)
		self.SetCenterPosition()
		self.SetTop()
		self.IsShowFlag = True

	def Close(self):
		self.Hide()
		self.IsShowFlag = False

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def IsShowWindow(self):
		return self.IsShowFlag

if __name__ == "__main__":

	import app
	import wndMgr
	import systemSetting
	import mouseModule
	import grp
	import ui
	import chr
	import background
	import player

	#wndMgr.SetOutlineFlag(True)

	app.SetMouseHandler(mouseModule.mouseController)
	app.SetHairColorEnable(True)
	wndMgr.SetMouseHandler(mouseModule.mouseController)
	wndMgr.SetScreenSize(systemSetting.GetWidth(), systemSetting.GetHeight())
	app.Create("METIN2 CLOSED BETA", systemSetting.GetWidth(), systemSetting.GetHeight(), 1)
	mouseModule.mouseController.Create()


	wnd = SystemDialog()
	wnd.LoadDialog()
	wnd.Show()

	app.Loop()

