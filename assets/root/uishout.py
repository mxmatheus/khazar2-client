import ui
import constInfo

class ShoutManager(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.board = None
		self.baslat = None
		self.durdur = None
		self.temizle = None
		self.bilgi = None
		self.yazi = None
		self.LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "uiscript/shout.py")
		except Exception:
			import exception
			exception.Abort("ShoutManager.LoadWindow.LoadScript")

		try:
			GetObject = self.GetChild
			self.board = GetObject("board")
			self.baslat = GetObject("baslat")
			self.durdur = GetObject("durdur")
			self.temizle = GetObject("temizle")
			self.bilgi = GetObject("bilgi")
			self.yazi = GetObject("CommentValue")

			self.baslat.SetEvent(ui.__mem_func__(self.Baslat))
			self.durdur.SetEvent(ui.__mem_func__(self.Durdur))
			self.temizle.SetEvent(ui.__mem_func__(self.Temizle))
			self.board.SetCloseEvent(ui.__mem_func__(self.Close))
		except Exception:
			import exception
			exception.Abort("ShoutManager.LoadWindow.BindObject")

	def Destroy(self):
		self.ClearDictionary()
		self.board = None
		self.baslat = None
		self.durdur = None
		self.temizle = None
		self.bilgi = None
		self.yazi = None

	def _UpdateStatusText(self):
		if not self.bilgi:
			return
		if constInfo.auto_shout_status == 1:
			self.bilgi.SetText("|cff00ccffGönderilecek mesajı yazın. |cff00ff00(Durum: Aktif)|r")
		else:
			self.bilgi.SetText("|cff00ccffGönderilecek mesajı yazın. |cffFDD017(Durum: Pasif)|r")

	def Open(self):
		self._UpdateStatusText()
		self.Show()
		self.SetCenterPosition()
		self.SetTop()
		if self.yazi:
			self.yazi.SetFocus()

	def Toggle(self):
		if self.IsShow():
			self.Close()
		else:
			self.Open()

	def OnUpdate(self):
		self._UpdateStatusText()

	def Temizle(self):
		if self.yazi:
			self.yazi.SetText("")

	def Baslat(self):
		if not self.yazi:
			return
		msg = self.yazi.GetText().strip()
		if not msg:
			return
		constInfo.auto_shout_text = msg
		constInfo.auto_shout_status = 1
		constInfo.auto_shout_timer = 0
		self._UpdateStatusText()

	def Durdur(self):
		constInfo.auto_shout_text = ""
		constInfo.auto_shout_status = 0
		self._UpdateStatusText()

	def Close(self):
		if self.yazi:
			self.yazi.KillFocus()
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True
