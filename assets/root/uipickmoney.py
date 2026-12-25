import wndMgr
import ui
import ime
import app

class PickMoneyDialog(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)

		self.unitValue = 1
		self.maxValue = 0
		self.eventAccept = 0
		self.isMultiSplit = False
		self.multiSplitCheckBox = None

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadDialog(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/PickMoneyDialog.py")
		except:
			import exception
			exception.Abort("MoneyDialog.LoadDialog.LoadScript")

		try:
			self.board = self.GetChild("board")
			self.maxValueTextLine = self.GetChild("max_value")
			self.pickValueEditLine = self.GetChild("money_value")
			self.acceptButton = self.GetChild("accept_button")
			self.cancelButton = self.GetChild("cancel_button")
		except:
			import exception
			exception.Abort("MoneyDialog.LoadDialog.BindObject")

		self.pickValueEditLine.SetReturnEvent(ui.__mem_func__(self.OnAccept))
		self.pickValueEditLine.SetEscapeEvent(ui.__mem_func__(self.Close))
		self.acceptButton.SetEvent(ui.__mem_func__(self.OnAccept))
		self.cancelButton.SetEvent(ui.__mem_func__(self.Close))
		self.board.SetCloseEvent(ui.__mem_func__(self.Close))

		self.multiSplitCheckBox = ui.CheckBoxRefine()
		self.multiSplitCheckBox.SetParent(self.board)
		self.multiSplitCheckBox.SetPosition(22, 59)
		self.multiSplitCheckBox.SetTextInfo("Toplu ayır")
		self.multiSplitCheckBox.SetCheckStatus(False)
		self.multiSplitCheckBox.SetEvent(ui.__mem_func__(self.__OnToggleMultiSplit), "ON_CHECK", True)
		self.multiSplitCheckBox.SetEvent(ui.__mem_func__(self.__OnToggleMultiSplit), "ON_UNCKECK", False)
		self.multiSplitCheckBox.Hide()

	def __OnToggleMultiSplit(self, eventType, flag):
		self.isMultiSplit = flag

	def Destroy(self):
		self.ClearDictionary()
		self.eventAccept = 0
		self.maxValue = 0
		self.pickValueEditLine = 0		
		self.acceptButton = 0
		self.cancelButton = 0
		self.multiSplitCheckBox = None
		self.isMultiSplit = False
		self.board = None

	def SetTitleName(self, text):
		self.board.SetTitleName(text)

	def SetAcceptEvent(self, event):
		self.eventAccept = event

	def SetMax(self, max):
		self.pickValueEditLine.SetMax(max)

	def Open(self, maxValue, unitValue = 1, enableMultiSplit = False):
		self.isMultiSplit = False
		if self.multiSplitCheckBox:
			self.multiSplitCheckBox.SetCheckStatus(False)
			if enableMultiSplit:
				self.SetSize(170, 114)
				self.board.SetSize(170, 114)
				self.acceptButton.SetPosition(170/2 - 61 - 5, 82)
				self.cancelButton.SetPosition(170/2 + 5, 82)
				self.multiSplitCheckBox.Show()
			else:
				self.SetSize(170, 90)
				self.board.SetSize(170, 90)
				self.acceptButton.SetPosition(170/2 - 61 - 5, 58)
				self.cancelButton.SetPosition(170/2 + 5, 58)
				self.multiSplitCheckBox.Hide()

		width = self.GetWidth()
		(mouseX, mouseY) = wndMgr.GetMousePosition()

		if mouseX + width/2 > wndMgr.GetScreenWidth():
			xPos = wndMgr.GetScreenWidth() - width
		elif mouseX - width/2 < 0:
			xPos = 0
		else:
			xPos = mouseX - width/2

		self.SetPosition(xPos, mouseY - self.GetHeight() - 20)

		if app.IsRTL():
			self.maxValueTextLine.SetText("/" + str(maxValue))
		else:
			self.maxValueTextLine.SetText(" / " + str(maxValue))

		self.pickValueEditLine.SetText(str(unitValue))
		self.pickValueEditLine.SetFocus()

		ime.SetCursorPosition(1)

		self.unitValue = unitValue
		self.maxValue = maxValue
		self.Show()
		self.SetTop()

	def Close(self):
		self.pickValueEditLine.KillFocus()
		self.Hide()

	def OnAccept(self):

		text = self.pickValueEditLine.GetText()

		if len(text) > 0 and text.isdigit():

			money = int(text)
			money = min(money, self.maxValue)

			if self.multiSplitCheckBox and self.multiSplitCheckBox.IsShow():
				self.isMultiSplit = bool(self.multiSplitCheckBox.GetCheckStatus())
			else:
				self.isMultiSplit = False

			if money > 0:
				if self.eventAccept:
					self.eventAccept(money)

		self.Close()
