import ui
import uiScriptLocale
import net
import app

SKILL_NAMES = {
	0 : [getattr(uiScriptLocale, "skillchoose_warrior1", "Bedensel Savaşçı"), getattr(uiScriptLocale, "skillchoose_warrior2", "Zihinsel Savaşçı")],
	1 : [getattr(uiScriptLocale, "skillchoose_ninja1", "Yakın Dövüş"), getattr(uiScriptLocale, "skillchoose_ninja2", "Uzak Dövüş")],
	2 : [getattr(uiScriptLocale, "skillchoose_sura1", "Büyülü Silah"), getattr(uiScriptLocale, "skillchoose_sura2", "Kara Büyü")],
	3 : [getattr(uiScriptLocale, "skillchoose_shaman1", "Ejderha Gücü"), getattr(uiScriptLocale, "skillchoose_shaman2", "İyileştirme")],
}

class SkillChoose(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.titleBar = None
		self.selectbutton1 = None
		self.selectbutton2 = None
		self.isLoaded = False
		self.raceNum = 0
		if getattr(app, "ENABLE_ANIMATION_UI", 0):
			self.AddFlag("animation")

	def __LoadWindow(self, raceNum):
		if self.isLoaded:
			return
		self.isLoaded = True
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/skillchoosewindow.py")
		except Exception:
			import exception
			exception.Abort("SkillChoose.LoadWindow.LoadObject")

		try:
			self.titleBar = self.GetChild("titlebar")
			self.selectbutton1 = self.GetChild("SelectButton1")
			self.selectbutton2 = self.GetChild("SelectButton2")
		except Exception:
			import exception
			exception.Abort("SkillChoose.LoadWindow.BindObject")

		self.titleBar.SetCloseEvent(ui.__mem_func__(self.Close))
		self.selectbutton1.SetEvent(lambda arg=1: self.clickButtons(arg))
		self.selectbutton2.SetEvent(lambda arg=2: self.clickButtons(arg))
		self._UpdateButtonTexts(raceNum)

	def _UpdateButtonTexts(self, raceNum):
		names = SKILL_NAMES.get(raceNum, SKILL_NAMES[0])
		if self.selectbutton1:
			self.selectbutton1.SetText(names[0])
		if self.selectbutton2:
			self.selectbutton2.SetText(names[1])

	def clickButtons(self, arg):
		net.SendSkillChooseInfo(arg)
		self.Close()

	def Open(self, raceNum):
		self.raceNum = raceNum
		self.__LoadWindow(raceNum)
		self._UpdateButtonTexts(raceNum)
		self.SetCenterPosition()
		self.SetTop()
		self.Show()

	def Close(self):
		self.Hide()

	def Destroy(self):
		self.Hide()
		self.ClearDictionary()
		self.titleBar = None
		self.selectbutton1 = None
		self.selectbutton2 = None
		self.isLoaded = False

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def OnPressExitKey(self):
		self.Close()
		return True

	def __del__(self):
		ui.ScriptWindow.__del__(self)

skillchoose = SkillChoose()
