#static
import ui, constInfo, uiSelectMusic, musicInfo, localeInfo, uiScriptLocale

# dynamic
import dbg, player, chat, wndMgr, net, systemSetting, snd, pack
import time
MUSIC_FILENAME_MAX_LEN = 25
blockMode = 0
IMG_DIR = "d:/ymir work/ui/game/advanced_game_options/"
TEXT_MAIN_COLOR = "|cffcab5a4"

# If you add a new category, you need to add a new dictionary entry to the option_data list and 
# create a new game_option_*.py file in the uiscript/advanced_game_options folder
# The dictionary entry should have the following structure:
# {
#	 "category": "Category Name",
#	 "subcategories": []
# }
# The "category" key should contain the name of the category
# The "subcategories" are self added by the GetTitleTextLines function and should be left empty
# Add a 16x16 icon to the category_icons folder with the same name as the category in lowercase

option_data = [
    {
        "category": "Interface", # uiscript/advanced_game_options/game_option_0.py
        "subcategories": []
    },
    {
        "category": "Game", # uiscript/advanced_game_options/game_option_1.py
        "subcategories": []
    },
    {
        "category": "Environment", # uiscript/advanced_game_options/game_option_2.py
        "subcategories": []
    },
    {
        "category": "Sound", # uiscript/advanced_game_options/game_option_3.py
        "subcategories": []
    },
    {
        "category": "Graphics", # uiscript/advanced_game_options/game_option_4.py
        "subcategories": []
    }
]

class AdvancedGameOptionsWindow(ui.BoardWithTitleBar):
	def __del__(self):
		ui.BoardWithTitleBar.__del__(self)
	def Destroy(self):
		self.pvpModeButtonDict={}
		self.blockButtonList=[]
		self.viewChatButtonList = []
		self.nameColorModeButtonList = []
		self.viewTargetBoardButtonList=[]
		self.alwaysShowNameButtonList=[]
		self.showDamageButtonList=[]
		self.showsalesTextButtonList=[]
		self.cameraModeButtonList=[]
		self.fogModeButtonList = []
		self.scrollbar_is_show = False

		self.ctrlSoundVolume = None
		self.ctrlMusicVolume = None
		self.selectMusicFile = None
		self.selectMusicButton = None
		self.musicListDlg = None

		for j in range(10):
			for x in range(10):
				if ("optionWindow%d"%(j) in self.children):
					window = self.children["optionWindow%d"%(j)]
					if window:
						window.Hide()
						window.scrollBar = None
						window.ClearDictionary()
						window.Destroy()
		self.children = {}
		self.Hide()

	def __init__(self):
		ui.BoardWithTitleBar.__init__(self)
		self.children = {}
		self.Destroy()
		self.scrollbar_is_show = False
		self.__LoadWindow()
		self.SetTitleName(uiScriptLocale.GAMEOPTION_TITLE)
		self.last_update_time = time.time()
		self.animation_interval = 0.01  # Adjust this value to control the speed
		self.text_directions = {}  # Dictionary t0 track the direction of each text line
		self.original_texts = {}  # Dictionary t0 store the original text
		self.expected_ending_texts = {}  # Dictionary t0 store the expected ending text
		self.default_texts = {}  # Dictionary t0 store the default text
		self.text_iteration = {}  # Dictionary t0 store the length of the text
		self.text_length = {}

		self.text_nr_of_letters_hidden = {}
		self.text_nr_of_letters_revealed = {}



	def __LoadWindow(self):
		self.AddFlag("movable")
		self.AddFlag("attach")

		bg = ui.ImageBox()
		bg.SetParent(self)
		bg.AddFlag("attach")
		bg.SetPosition(10, 33)
		bg.LoadImage(IMG_DIR + "background.png")
		bg.Show()
		self.children["bg"] = bg		

		categoryScrollBoard = ui.Window()
		categoryScrollBoard.SetParent(self)
		categoryScrollBoard.SetPosition(10, 33)
		categoryScrollBoard.SetSize(218, 406)
		categoryScrollBoard.Show()
		self.children["categoryScrollBoard"] = categoryScrollBoard

		searchBoard = ui.Window()
		searchBoard.SetParent(self)
		searchBoard.SetPosition(10, 33)
		searchBoard.SetSize(218, 36)
		searchBoard.Show()
		self.children["searchBoard"] = searchBoard			

		self.search_bg = ui.ImageBox()
		self.search_bg.SetParent(self.children["searchBoard"])
		self.search_bg.SetPosition(5, 5)
		self.search_bg.LoadImage(IMG_DIR + "search_bg.png")
		self.search_bg.Show()
		categoryListTop = self.search_bg.GetHeight() + 10
		categoryListHeight = bg.GetHeight() - categoryListTop - 4
		categoryListWindow = ui.Window()
		categoryListWindow.SetParent(self.children["categoryScrollBoard"])
		categoryListWindow.SetPosition(0, categoryListTop)
		categoryListWindow.SetSize(206, categoryListHeight)
		categoryListWindow.Show()
		self.children["categoryListWindow"] = categoryListWindow

		self.searchButton = ui.Button()
		self.searchButton.SetParent(self.search_bg)
		self.searchButton.SetUpVisual(IMG_DIR + "btn_search_1.png")
		self.searchButton.SetOverVisual(IMG_DIR + "btn_search_2.png")
		self.searchButton.SetDownVisual(IMG_DIR + "btn_search_3.png")
		self.searchButton.SetPosition(self.search_bg.GetWidth()- self.searchButton.GetWidth()+3, -2)
		self.searchButton.SAFE_SetEvent(self.StartSearch)
		self.searchButton.Show()

		self.CancelSearchButton = ui.Button()
		self.CancelSearchButton.SetParent(self.search_bg)
		self.CancelSearchButton.SetUpVisual(IMG_DIR + "search_btn_x_0.png")
		self.CancelSearchButton.SetOverVisual(IMG_DIR + "search_btn_x_1.png")
		self.CancelSearchButton.SetDownVisual(IMG_DIR + "search_btn_x_2.png")
		self.CancelSearchButton.SetPosition(self.search_bg.GetWidth()-56, self.search_bg.GetHeight() / 2 - self.search_bg.GetHeight() / 2 + 2)
		self.CancelSearchButton.SAFE_SetEvent(self.OnPressNameEscapeKey)
		self.CancelSearchButton.Hide()			

		self.searchEdit = ui.EditLine()
		self.searchEdit.SetParent(self.search_bg)
		self.searchEdit.SetMax(50)
		self.searchEdit.SetSize(self.search_bg.GetWidth() - self.searchButton.GetWidth() - self.CancelSearchButton.GetWidth() - 10, 15)
		self.searchEdit.SetPosition(10, self.search_bg.GetHeight() / 2 - 15 / 2)
		#self.searchEdit.SetOverlayText("Search..")
		self.searchEdit.SetLimitWidth(self.searchEdit.GetWidth())
		self.searchEdit.SetEscapeEvent(ui.__mem_func__(self.OnPressNameEscapeKey))
		#self.searchEdit.SetUpdateEvent(ui.__mem_func__(self.ShowHideCancelSearchButton))
		self.searchEdit.SetReturnEvent(ui.__mem_func__(self.StartSearch))
		self.searchEdit.SetOutline()
		self.searchEdit.Show()	

		self.children["filteringEnabled"] = False

		self.scrollBar2 = ScrollBarNew()
		self.scrollBar2.SetParent(self.children["categoryScrollBoard"])
		self.scrollBar2.SetPosition(207, self.search_bg.GetHeight() + 10)
		self.scrollBar2.SetScrollBarSize(bg.GetHeight()-self.search_bg.GetHeight() - 14)
		self.scrollBar2.SetScrollEvent(self.OnScroll)
		self.scrollBar2.Show()
		self.children["categoryScrollBoard"].OnMouseWheel = ui.__mem_func__(self.OnMouseWheelCategories)

		self.categoryButtons = []

		self.GetTitleTextLines()

		try:
			import app as _app
			hasClipMask = getattr(_app, "__BL_CLIP_MASK__", 0)
		except Exception:
			hasClipMask = 0
		for optionIndex, category_data in enumerate(option_data):
			key = category_data["category"]
			categoryButton = ui.Button()
			categoryButton.SetParent(self.children["categoryListWindow"])
			categoryButton.SetUpVisual(IMG_DIR + "btn_cat_1.png")
			categoryButton.SetOverVisual(IMG_DIR + "btn_cat_2.png")
			categoryButton.SetDownVisual(IMG_DIR + "btn_cat_3.png")
			categoryButton.SetPosition(5, optionIndex * (categoryButton.GetHeight() + 5))
			categoryButton.SetTextAlignLeft(TEXT_MAIN_COLOR+key, 50, 0)
			categoryButton.SAFE_SetEvent(self.ClickCategory, optionIndex)
			if hasClipMask:
				categoryButton.SetClippingMaskWindow(self.children["categoryListWindow"])
			category_icon = ui.Button()
			category_icon.SetParent(categoryButton)
			category_icon.SetUpVisual(IMG_DIR + "category_icons/" + key.lower() + ".png")
			category_icon.SetOverVisual(IMG_DIR + "category_icons/" + key.lower() + ".png")
			category_icon.SetDownVisual(IMG_DIR + "category_icons/" + key.lower() + ".png")
			category_icon.SetPosition(0, 0)
			category_icon.SAFE_SetEvent(self.ClickCategory, optionIndex)
			if hasClipMask:
				category_icon.SetClippingMaskWindow(self.children["categoryListWindow"])
			category_icon.Show()
			expand_icon = ui.Button()
			expand_icon.SetParent(categoryButton)
			expand_icon.SetUpVisual(IMG_DIR + "arrow_up.png")
			expand_icon.SetOverVisual(IMG_DIR + "arrow_up.png")
			expand_icon.SetDownVisual(IMG_DIR + "arrow_up.png")
			expand_icon.SetPosition(categoryButton.GetWidth() - 25, categoryButton.GetHeight()/2-expand_icon.GetHeight()/2)
			expand_icon.SAFE_SetEvent(self.ClickCategory, optionIndex)
			if hasClipMask:
				expand_icon.SetClippingMaskWindow(self.children["categoryListWindow"])
			expand_icon.Show()
			categoryButton.Show()
			self.children["titleBtn%d" % optionIndex] = categoryButton
			self.children["category_icon%d" % optionIndex] = category_icon
			self.children["expand_icon%d" % optionIndex] = expand_icon
			self.categoryButtons.append(categoryButton)
			self.children["is_expanded%d" % optionIndex] = False
			for categoryIndex, keyEx in enumerate(category_data["subcategories"]):
				subcategoryButton = ui.Button()
				subcategoryButton.SetParent(self.children["categoryListWindow"])
				subcategoryButton.SetUpVisual(IMG_DIR + "subcat_1.png")
				subcategoryButton.SetOverVisual(IMG_DIR + "subcat_2.png")
				subcategoryButton.SetDownVisual(IMG_DIR + "subcat_3.png")
				subcategoryButton.SetPosition(5, categoryButton.GetHeight() + (categoryIndex * (subcategoryButton.GetHeight())))
				subcategoryButton.SAFE_SetEvent(self.ClickSubcategory, optionIndex, categoryIndex)
				subcategoryButton.SetTextAlignLeft(TEXT_MAIN_COLOR+keyEx, 13, -2)
				if hasClipMask:
					subcategoryButton.SetClippingMaskWindow(self.children["categoryListWindow"])
				subcategoryButton.Hide()
				self.children["subcategoryButton%d%d" % (optionIndex, categoryIndex)] = subcategoryButton
				optionWindow = self.CreateOptionWindow(bg, optionIndex)
				self.children["optionWindow%d" % (optionIndex)] = optionWindow
		self.ClickCategory(0)
		self.scrollBar2.SetPos(0)
		self.SetSize(bg.GetWidth() + 21, bg.GetHeight() + 44)
		self.SetCenterPosition()
		self.UpdateScrollBar()

	def ShowHideCancelSearchButton(self):
		if not self.searchEdit:
			return

		if self.searchEdit.GetText() == "":
			self.CancelSearchButton.Hide()
		else:
			self.CancelSearchButton.Show()

	def OnPressNameEscapeKey(self):
		if not self.searchEdit:
			return
		
		if self.searchEdit.GetText() == "":
			self.OnPressEscapeKey()
		else:
			self.searchEdit.SetText("")
			self.ShowHideCancelSearchButton()
			self.StartSearch()

	def StartSearch(self):
		searchText = self.searchEdit.GetText().strip().lower()
		if not searchText:
			self.children["filteringEnabled"] = False
			if "filterWindow" in self.children and self.children["filterWindow"]:
				self.children["filterWindow"].Hide()
			self.ClickSubcategory(self.children.get("optionType", 0), self.children.get("categoryType", 0))
			return
		self.children["filteringEnabled"] = True
		if "filterWindow" in self.children and self.children["filterWindow"]:
			self.children["filterWindow"].Hide()
			self.children["filterWindow"].ClearDictionary()
		for categoryIndex in range(len(option_data)):
			if ("optionWindow%d" % categoryIndex) in self.children:
				self.children["optionWindow%d" % categoryIndex].Hide()
		scriptWindow = ui.ScriptWindow()
		scriptWindow.SetParent(self.children["bg"])
		pyScrLoader = ui.PythonScriptLoader()
		fileName = "UIScript/advanced_game_options/game_option_filter.py"
		windowHeight = 0
		if pack.Exist(fileName):
			pyScrLoader.LoadScriptFile(scriptWindow, fileName)
			self.children["filteredWindow"] = scriptWindow
			yPos = 5
			for optionParent in scriptWindow.Children:
				found = False
				for component in optionParent.Children:
					if isinstance(component, (ui.ExpandedImageBox, ui.ImageBox)):
						for child2 in component.Children:
							try:
								if searchText in child2.GetText().lower():
									found = True
							except Exception:
								pass
					elif not isinstance(component, (ui.SliderBar_AdvancedGameOptions, ui.SliderBar)):
						try:
							if searchText in component.GetText().lower():
								found = True
						except Exception:
							pass
						for child2 in getattr(component, "Children", ()):
							try:
								if searchText in child2.GetText().lower():
									found = True
							except Exception:
								pass
				if not found:
					optionParent.Hide()
				else:
					optionParent.SetPosition(0, yPos)
					optionParent.Show()
					yPos += optionParent.GetHeight()
			windowHeight = yPos
		self.LoadCategoryOptions(scriptWindow, 0)
		self.children["filterWindow"] = scriptWindow
		if windowHeight > 5:
			self.children["filteredWindowHeight"] = windowHeight
			scrollBar = ScrollBarNew()
			scrollBar.SetParent(scriptWindow)
			scrollBar.SetPosition(scriptWindow.GetWidth()-scrollBar.GetWidth()-3, 3)
			scrollBar.SetScrollBarSize(scriptWindow.GetHeight()-6)
			scrollBar.Hide()
			scrollBar.SetScrollEvent(ui.__mem_func__(self.UpdateScrollBar))
			scriptWindow.scrollBar = scrollBar
			scriptWindow.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)
			for child in scriptWindow.Children:
				(_x, _y) = child.GetLocalPosition()
				child.exPos = (_x, _y)
				child.SetPosition(_x, _y)
			scriptWindow.Show()
		else:
			scriptWindow.scrollBar = None
			scriptWindow.Show()
		self.UpdateScrollBar()
	def Open(self):
		self.RefreshBlock()
		self.Show()
	def OnPressEscapeKey(self):
		self.Hide()
		return True
	def __ClickRadioButton(self, buttonList, buttonIndex):
		try:
			btn=buttonList[buttonIndex]
		except IndexError:
			return
		for eachButton in buttonList:
			eachButton.SetUp()
		btn.Down()

	def IsCanContinue(self, dictKey):
		if dictKey == "index":
			return True
		return False

	def GetTitleTextLines(self):
		title_text_lines = []
		scriptWindow = ui.ScriptWindow()
		scriptWindow.SetParent(self)
		title_text_lines_with_y = []
		for category_data in option_data:
			category_data["subcategories"] = [] 
		for categoryIndex, category_data in enumerate(option_data):
			fileName = "UIScript/advanced_game_options/game_option_%d.py" % (categoryIndex)
			
			pyScrLoader = ui.PythonScriptLoader()
			if pack.Exist(fileName):
				pyScrLoader.LoadScriptFile(scriptWindow, fileName)
				elementDictionary = scriptWindow.ElementDictionary
				for childName, child in elementDictionary.items():
					if childName.startswith("title_"):
						child_y = child.GetGlobalPosition()[1] - scriptWindow.GetGlobalPosition()[1]
						title_text_lines_with_y.append([categoryIndex, child.GetText(), child_y])

		title_text_lines_with_y.sort(key=lambda x: (x[0],x[2]))
		for child in title_text_lines_with_y:
			option_data[child[0]]["subcategories"].append(child[1])

	def ClickCategory(self, optionType):
		is_expanded = self.children["is_expanded%d" % optionType]
		self.children["is_expanded%d" % optionType] = not is_expanded
		is_expanded = not is_expanded

		for j in range(len(option_data)):
			if ("titleBtn%d" % j in self.children):
				categoryBtn = self.children["titleBtn%d" % j]
				expand_icon = self.children["expand_icon%d" % j]
				if j == optionType:
					if is_expanded:
						categoryBtn.SetUpVisual(IMG_DIR + "btn_cat_3.png")
						categoryBtn.SetOverVisual(IMG_DIR + "btn_cat_3.png")
						categoryBtn.SetDownVisual(IMG_DIR + "btn_cat_3.png")
						expand_icon.SetUpVisual(IMG_DIR + "arrow_down.png")
						expand_icon.SetOverVisual(IMG_DIR + "arrow_down.png")
						expand_icon.SetDownVisual(IMG_DIR + "arrow_down.png")		

					else:
						categoryBtn.SetUpVisual(IMG_DIR + "btn_cat_1.png")
						categoryBtn.SetOverVisual(IMG_DIR + "btn_cat_2.png")
						categoryBtn.SetDownVisual(IMG_DIR + "btn_cat_3.png")
						expand_icon.SetUpVisual(IMG_DIR + "arrow_up.png")
						expand_icon.SetOverVisual(IMG_DIR + "arrow_up.png")
						expand_icon.SetDownVisual(IMG_DIR + "arrow_up.png")		

		for j in range(10):
			if ("subcategoryButton%d%d" % (optionType, j) in self.children):
				subcategoryButton = self.children["subcategoryButton%d%d" % (optionType, j)]
				if is_expanded:
					subcategoryButton.Hide()
				else:
					subcategoryButton.Show()

		if is_expanded:
			self.ClickSubcategory(optionType, 0)
		self.RepositionCategoryButtons()
		self.OnScroll()

	def ClickSubcategory(self, optionType, categoryType):
		if ("filteringEnabled" in self.children):
			self.children["filteringEnabled"] = False
			if ("filterWindow" in self.children):
				self.children["filterWindow"].Hide()
		if ("optionType" in self.children):
			if self.children["optionType"] != optionType:
				self.scrollbar_is_show = False
		for j in range(len(option_data)):
				if ("optionWindow%d" % (j) in self.children):
					self.children["optionWindow%d" % (j)].Hide()

		for j in range(len(option_data)):
			for x in range(10):
				if ("subcategoryButton%d%d" % (j, x) in self.children):
					subcategoryBtn = self.children["subcategoryButton%d%d" % (j, x)]
					if j == optionType and x == categoryType:
						subcategoryBtn.SetUpVisual(IMG_DIR + "subcat_3.png")
						subcategoryBtn.SetOverVisual(IMG_DIR + "subcat_3.png")
						subcategoryBtn.SetDownVisual(IMG_DIR + "subcat_3.png")
						subcategoryBtn.Down()
					else:
						subcategoryBtn.SetUpVisual(IMG_DIR + "subcat_1.png")
						subcategoryBtn.SetOverVisual(IMG_DIR + "subcat_2.png")
						subcategoryBtn.SetDownVisual(IMG_DIR + "subcat_3.png")
						subcategoryBtn.SetUp()

		self.children["optionType"] = optionType
		self.children["categoryType"] = categoryType
		if ("optionWindow%d" % (optionType) in self.children):
			self.LoadCategoryOptions(self.children["optionWindow%d" % (optionType)], optionType)
			self.children["optionWindow%d" % (optionType)].Show()

		self.UpdateScrollBar()
		self.GoToSubcategory(option_data[optionType]["subcategories"][categoryType])


	def RepositionCategoryButtons(self):
		yPos = 0
		for i in range(len(option_data)):
			if ("titleBtn%d" % i in self.children):
				categoryButton = self.children["titleBtn%d" % i]
				categoryButton.SetPosition(5, yPos)
				yPos += categoryButton.GetHeight() + 5
				if self.children.get("is_expanded%d" % i, False):
					for j in range(10):
						if ("subcategoryButton%d%d" % (i, j) in self.children):
							subcategoryButton = self.children["subcategoryButton%d%d" % (i, j)]
							subcategoryButton.SetPosition(5, yPos - 5)
							subcategoryButton.Show()
							yPos += subcategoryButton.GetHeight()
						else:
							break
				else:
					for j in range(10):
						if ("subcategoryButton%d%d" % (i, j) in self.children):
							self.children["subcategoryButton%d%d" % (i, j)].Hide()
		totalHeight = yPos
		visibleHeight = self.children["categoryListWindow"].GetHeight()
		if totalHeight > visibleHeight:
			self.scrollBar2.SetMiddleBarSize(max(0.1, float(visibleHeight) / float(totalHeight)))
			self.scrollBar2.Show()
		else:
			self.scrollBar2.SetPos(0)
			self.scrollBar2.Hide()
		self.OnScroll()
	def CalculateTotalHeight(self):
		yPos = 0
		for i in range(len(option_data)):
			if ("titleBtn%d" % i in self.children):
				yPos += self.children["titleBtn%d" % i].GetHeight() + 5
				if self.children.get("is_expanded%d" % i, False):
					for j in range(10):
						if ("subcategoryButton%d%d" % (i, j) in self.children):
							yPos += self.children["subcategoryButton%d%d" % (i, j)].GetHeight()
						else:
							break
		return yPos
	def OnScroll(self):
		pos = self.scrollBar2.GetPos()
		totalHeight = self.CalculateTotalHeight()
		visibleHeight = self.children["categoryListWindow"].GetHeight()
		scrollHeight = max(0, totalHeight - visibleHeight)
		yPos = -int(pos * scrollHeight)
		for i in range(len(option_data)):
			if ("titleBtn%d" % i in self.children):
				categoryButton = self.children["titleBtn%d" % i]
				categoryButton.SetPosition(5, yPos)
				yPos += categoryButton.GetHeight() + 5
				if self.children.get("is_expanded%d" % i, False):
					for j in range(10):
						if ("subcategoryButton%d%d" % (i, j) in self.children):
							subcategoryButton = self.children["subcategoryButton%d%d" % (i, j)]
							subcategoryButton.SetPosition(5, yPos - 5)
							subcategoryButton.Show()
							yPos += subcategoryButton.GetHeight()
						else:
							break
				else:
					for j in range(10):
						if ("subcategoryButton%d%d" % (i, j) in self.children):
							self.children["subcategoryButton%d%d" % (i, j)].Hide()
		self.UpdateCategoryRenderingRect()
	def UpdateCategoryRenderingRect(self):
		visibleHeight = self.children["categoryListWindow"].GetHeight()
		for i in range(len(option_data)):
			if ("titleBtn%d" % i in self.children):
				categoryButton = self.children["titleBtn%d" % i]
				bh = categoryButton.GetHeight()
				(_, by) = categoryButton.GetLocalPosition()
				if by + bh <= 0 or by >= visibleHeight:
					categoryButton.Hide()
				else:
					categoryButton.Show()
					if by < 0:
						categoryButton.SetRenderingRect(0, ui.calculateRect(bh - abs(by), bh), 0, 0)
					elif by + bh > visibleHeight:
						categoryButton.SetRenderingRect(0, 0, 0, ui.calculateRect(max(0, visibleHeight - by), bh))
					else:
						categoryButton.SetRenderingRect(0, 0, 0, 0)
					if categoryButton.ButtonText:
						if by < -10 or by + bh > visibleHeight + 10:
							categoryButton.ButtonText.Hide()
						else:
							categoryButton.ButtonText.Show()
					for iconKey in ("category_icon%d" % i, "expand_icon%d" % i):
						ic = self.children[iconKey]
						ih = ic.GetHeight()
						iy = by + bh / 2 - ih / 2
						if iy < 0:
							ic.SetRenderingRect(0, ui.calculateRect(ih - abs(iy), ih), 0, 0)
						elif iy + ih > visibleHeight:
							ic.SetRenderingRect(0, 0, 0, ui.calculateRect(max(0, visibleHeight - iy), ih))
						else:
							ic.SetRenderingRect(0, 0, 0, 0)
				if self.children.get("is_expanded%d" % i, False):
					for j in range(10):
						if ("subcategoryButton%d%d" % (i, j) in self.children):
							sb = self.children["subcategoryButton%d%d" % (i, j)]
							sh = sb.GetHeight()
							(_, sy) = sb.GetLocalPosition()
							if sy + sh <= 0 or sy >= visibleHeight:
								sb.Hide()
							else:
								sb.Show()
								if sy < 0:
									sb.SetRenderingRect(0, ui.calculateRect(sh - abs(sy), sh), 0, 0)
								elif sy + sh > visibleHeight:
									sb.SetRenderingRect(0, 0, 0, ui.calculateRect(max(0, visibleHeight - sy), sh))
								else:
									sb.SetRenderingRect(0, 0, 0, 0)
								if sb.ButtonText:
									if sy < -8 or sy + sh > visibleHeight + 8:
										sb.ButtonText.Hide()
									else:
										sb.ButtonText.Show()
	# Dont Touch #						
	def OnUpdate(self):
		current_time = time.time()
		if current_time - self.last_update_time < self.animation_interval:
			return

		self.last_update_time = current_time

		window = self.GetCurrentWindow()
		if window == None:
			return
		scriptChildrens = window.Children
		if len(scriptChildrens) == 0:
			return

		elementDictionary = window.ElementDictionary
		for childName, child in elementDictionary.items():
			(_x, _y) = child.GetGlobalPosition()
			childHeight = child.GetHeight()
			textLines = []
			if isinstance(child, ui.TextLine):
				textLines.append(child)

			for childItem in textLines:
				text = childItem.GetText()
				if text is None or len(text) == 0:
					continue
				if childItem.GetTextSize()[0] > 250 and text.endswith("..") == False:
					if childItem not in self.original_texts:
						self.original_texts[childItem] = text
						self.text_iteration[childItem] = len(text)
						self.text_length[childItem] = len(text)

					if childItem not in self.default_texts:
						while childItem.GetTextSize()[0] > 250 and len(text) > 0:
							text = text[:-1]
							childItem.SetText(text)
						if childItem not in self.text_nr_of_letters_hidden:
							self.text_nr_of_letters_hidden[childItem] = len(self.original_texts[childItem]) - len(text)
						self.default_texts[childItem] = text
						self.text_iteration[childItem] = len(text)
						text = self.default_texts[childItem][:-2] + ".."
						childItem.SetText(text)							

				xMouse, yMouse = wndMgr.GetMousePosition()
				x, y = childItem.GetGlobalPosition()
				is_hovered = (
					xMouse >= x and
					xMouse < x + childItem.GetTextSize()[0] and
					yMouse >= y and
					yMouse < y + childItem.GetTextSize()[1]
				)

				if is_hovered:
					if childItem.GetText().endswith(".."):
						text = childItem.SetText(self.default_texts[childItem])
						self.text_iteration[childItem] = len(self.default_texts[childItem])
						self.text_nr_of_letters_hidden[childItem] = len(self.original_texts[childItem]) - len(self.default_texts[childItem])
						self.text_nr_of_letters_revealed[childItem] = 0

					if text is None or len(text) == 0:
						continue
					if len(text) > 2 and childItem in self.original_texts:
						if childItem not in self.text_directions:
							self.text_directions[childItem] = "forward"

						if self.text_directions[childItem] == "backward":
							self.text_directions[childItem] = "forward"

						if self.text_directions[childItem] == "forward":
							if self.text_iteration[childItem] < len(self.original_texts[childItem]):
								expected_next_letter = self.original_texts[childItem][self.text_iteration[childItem]]
								self.text_iteration[childItem] += 1
								new_text = text[1:] + expected_next_letter

								childItem.SetText(new_text)
								if childItem.GetTextSize()[0] > 250:
									new_text = new_text[:-1]
									self.text_iteration[childItem] -= 1
									childItem.SetText(new_text)

								if childItem.GetTextSize()[0] < 250-5:
									childItem.SetText(new_text)									
	
								if childItem not in self.text_nr_of_letters_revealed:
									self.text_nr_of_letters_revealed[childItem] = 1
								else:
									self.text_nr_of_letters_revealed[childItem] += 1
				else:
					if childItem in self.text_directions and self.text_directions[childItem] == "forward":
						self.text_directions[childItem] = "backward"
					elif childItem in self.text_directions and self.text_directions[childItem] == "backward":
						if childItem in self.default_texts:
							text = childItem.GetText()
							prev_char_index = self.text_nr_of_letters_revealed.get(childItem, 0) - 1
							self.text_iteration[childItem] -= 1

							if prev_char_index >= 0:
								new_text = self.original_texts[childItem][prev_char_index] + text[:-1]
								childItem.SetText(new_text)
								self.text_nr_of_letters_revealed[childItem] = prev_char_index
								while childItem.GetTextSize()[0] > 250:
									new_text = new_text[:-1]
									self.text_iteration[childItem] -= 1
									childItem.SetText(new_text)
								while childItem.GetTextSize()[0] < 250 - 5 and prev_char_index > 0:
									prev_char_index -= 1
									new_text = self.original_texts[childItem][prev_char_index] + new_text
									childItem.SetText(new_text)
									self.text_nr_of_letters_revealed[childItem] = prev_char_index								
							else:
								self.text_directions[childItem] = "forward"
								childItem.SetText(self.default_texts[childItem])
								self.text_iteration[childItem] = len(self.default_texts[childItem])
								self.text_nr_of_letters_hidden[childItem] = len(self.original_texts[childItem]) - len(self.default_texts[childItem])
								self.text_nr_of_letters_revealed[childItem] = 0
								text = self.default_texts[childItem][:-2] + ".."
								childItem.SetText(text)								
	# Dont Touch #		

	def CreateOptionWindow(self, windowBG, optionIndex):
		scriptWindow = ui.ScriptWindow()
		scriptWindow.SetParent(windowBG)
		try:
			fileName = "UIScript/advanced_game_options/game_option_%d.py"%(optionIndex)
			pyScrLoader = ui.PythonScriptLoader()
			if pack.Exist(fileName):
				pyScrLoader.LoadScriptFile(scriptWindow, fileName)
				self.LoadCategoryOptions(scriptWindow, optionIndex)
			else:
				dbg.TraceError("[AdvancedGameOptions]Can't find script window for categoryIndex: %d"%(optionIndex))
		except Exception as msg:
			dbg.TraceError("AdvancedGameOptions.LoadScript - %s" % (msg))
		if scriptWindow.GetWidth() > 0:

			scrollBar = ScrollBarNew()
			scrollBar.SetParent(scriptWindow)
			scrollBar.SetPosition(scriptWindow.GetWidth()-scrollBar.GetWidth()-3,3)
			scrollBar.SetScrollBarSize(scriptWindow.GetHeight()-6)
			scrollBar.Hide()
			scrollBar.SetScrollEvent(ui.__mem_func__(self.UpdateScrollBar))
			scriptWindow.scrollBar = scrollBar
			scriptWindow.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)

			scriptChildrens = scriptWindow.Children
			for child in scriptChildrens:
				(_x,_y) = child.GetLocalPosition()
				child.exPos = (_x, _y)
				child.SetPosition(_x, _y)

			scriptWindow.Show()
		else:
			scriptWindow.scrollBar = None
		
		return scriptWindow

	def LoadCategoryOptions(self, scriptWindow, optionIndex):
		try:
			GetObject = scriptWindow.GetChild

			if optionIndex == 0 or self.children["filteringEnabled"]:#Interface-Options
					self.viewChatButtonList = []

					self.viewChatButtonList = GetObject("view_chat_off_button")
					self.viewChatButtonList.SetToggleUpEvent(self.__OnClickViewChat)
					self.viewChatButtonList.SetToggleDownEvent(self.__OnClickViewChat)
					self.RefreshViewChat()

			if optionIndex == 1 or self.children["filteringEnabled"]:#Game-Options
					self.pvpModeButtonDict={}
					self.blockButtonList=[]
					self.nameColorModeButtonList = []
					self.viewTargetBoardButtonList=[]
					self.alwaysShowNameButtonList=[]
					self.showsalesTextButtonList=[]

					self.pvpModeButtonDict[player.PK_MODE_PEACE] = GetObject("pvp_peace")
					self.pvpModeButtonDict[player.PK_MODE_PEACE].SAFE_SetEvent(self.__OnClickPvPModePeaceButton)
					self.pvpModeButtonDict[player.PK_MODE_REVENGE] = GetObject("pvp_revenge")
					self.pvpModeButtonDict[player.PK_MODE_REVENGE].SAFE_SetEvent(self.__OnClickPvPModeRevengeButton)
					self.pvpModeButtonDict[player.PK_MODE_GUILD] = GetObject("pvp_guild")
					self.pvpModeButtonDict[player.PK_MODE_GUILD].SAFE_SetEvent(self.__OnClickPvPModeGuildButton)
					self.pvpModeButtonDict[player.PK_MODE_FREE] = GetObject("pvp_free")
					self.pvpModeButtonDict[player.PK_MODE_FREE].SAFE_SetEvent(self.__OnClickPvPModeFreeButton)
					self.__SetPeacePKMode()

					block_exchange_button = GetObject("block_exchange_button")
					block_exchange_button.SetToggleUpEvent(self.__OnClickBlockExchangeButton)
					block_exchange_button.SetToggleDownEvent(self.__OnClickBlockExchangeButton)
					self.blockButtonList.append(block_exchange_button)

					block_party_button = GetObject("block_party_button")
					block_party_button.SetToggleUpEvent(self.__OnClickBlockPartyButton)
					block_party_button.SetToggleDownEvent(self.__OnClickBlockPartyButton)
					self.blockButtonList.append(block_party_button)

					block_guild_button = GetObject("block_guild_button")
					block_guild_button.SetToggleUpEvent(self.__OnClickBlockGuildButton)
					block_guild_button.SetToggleDownEvent(self.__OnClickBlockGuildButton)
					self.blockButtonList.append(block_guild_button)

					block_whisper_button = GetObject("block_whisper_button")
					block_whisper_button.SetToggleUpEvent(self.__OnClickBlockWhisperButton)
					block_whisper_button.SetToggleDownEvent(self.__OnClickBlockWhisperButton)
					self.blockButtonList.append(block_whisper_button)

					block_friend_button = GetObject("block_friend_button")
					block_friend_button.SetToggleUpEvent(self.__OnClickBlockFriendButton)
					block_friend_button.SetToggleDownEvent(self.__OnClickBlockFriendButton)
					self.blockButtonList.append(block_friend_button)

					block_party_request_button = GetObject("block_party_request_button")
					block_party_request_button.SetToggleUpEvent(self.__OnClickBlockPartyRequest)
					block_party_request_button.SetToggleDownEvent(self.__OnClickBlockPartyRequest)
					self.blockButtonList.append(block_party_request_button)
					self.RefreshBlock()

					self.nameColorModeButtonList.append(GetObject("name_color_normal"))
					self.nameColorModeButtonList[0].SAFE_SetEvent(self.__OnClickNameColorMode)
					self.nameColorModeButtonList.append(GetObject("name_color_empire"))
					self.nameColorModeButtonList[1].SAFE_SetEvent(self.__OnClickNameColorMode)
					self.RefreshNameColor()

					self.viewTargetBoardButtonList.append(GetObject("target_board_view"))
					self.viewTargetBoardButtonList[0].SAFE_SetEvent(self.__SetTargetBoardViewMode)
					self.viewTargetBoardButtonList.append(GetObject("target_board_no_view"))
					self.viewTargetBoardButtonList[1].SAFE_SetEvent(self.__SetTargetBoardViewMode)
					self.RefreshTargetBoard()
			if optionIndex == 2 or self.children["filteringEnabled"]:#Environment-Options

					self.showDamageButtonList=[]
					self.cameraModeButtonList=[]
					self.fogModeButtonList = []

					self.showDamageButtonList = GetObject("show_damage_on_button")
					self.showDamageButtonList.SetToggleUpEvent(self.__OnClickShowDamage)
					self.showDamageButtonList.SetToggleDownEvent(self.__OnClickShowDamage)
					self.RefreshShowDamage()

					try:
						self.extraAlwaysShowNameBtn = GetObject("extra_always_show_name_btn")
						self.extraAlwaysShowNameBtn.SetToggleUpEvent(self.__OnClickExtraAlwaysShowName)
						self.extraAlwaysShowNameBtn.SetToggleDownEvent(self.__OnClickExtraAlwaysShowName)
						self.RefreshExtraAlwaysShowName()

						self.extraShowSalesTextBtn = GetObject("extra_show_salestext_btn")
						self.extraShowSalesTextBtn.SetToggleUpEvent(self.__OnClickExtraShowSalesText)
						self.extraShowSalesTextBtn.SetToggleDownEvent(self.__OnClickExtraShowSalesText)
						self.RefreshExtraShowSalesText()

						self.extraBuffEffectBtn = GetObject("extra_buff_effect_btn")
						self.extraBuffEffectBtn.SetToggleUpEvent(self.__OnClickBLEffect, 0)
						self.extraBuffEffectBtn.SetToggleDownEvent(self.__OnClickBLEffect, 0)
						self.extraSkillEffectBtn = GetObject("extra_skill_effect_btn")
						self.extraSkillEffectBtn.SetToggleUpEvent(self.__OnClickBLEffect, 1)
						self.extraSkillEffectBtn.SetToggleDownEvent(self.__OnClickBLEffect, 1)
						self.RefreshBLEffects()
					except Exception:
						pass

					self.cameraModeButtonList.append(GetObject("camera_short"))
					self.cameraModeButtonList[0].SAFE_SetEvent(self.__OnClickCameraMode)
					self.cameraModeButtonList.append(GetObject("camera_long"))
					self.cameraModeButtonList[1].SAFE_SetEvent(self.__OnClickCameraMode)
					self.RefreshCameraMode()

					self.fogModeButtonList = []
					self.ctrlFOV = None

					self.skyboxButtonList = []

			if optionIndex == 3 or self.children["filteringEnabled"]:#Sound-Options

					self.ctrlSoundVolume = None
					self.ctrlMusicVolume = None
					self.selectMusicFile = None
					self.selectMusicButton = None
					self.musicListDlg = None

					ctrlSoundVolume = GetObject("sound_volume_controller")
					ctrlSoundVolume.SetSliderPos(float(systemSetting.GetSoundVolume()))
					ctrlSoundVolume.SetEvent(ui.__mem_func__(self.OnChangeSoundVolume))
					self.ctrlSoundVolume = ctrlSoundVolume

					ctrlMusicVolume = GetObject("music_volume_controller")
					ctrlMusicVolume.SetSliderPos(float(systemSetting.GetMusicVolume()))
					ctrlMusicVolume.SetEvent(ui.__mem_func__(self.OnChangeMusicVolume))
					self.ctrlMusicVolume = ctrlMusicVolume
					self.selectMusicButton = GetObject("bgm_button")
					self.selectMusicButton.SetToggleDownEvent(self.__OnClickChangeMusicButton)
					self.selectMusicFile = GetObject("bgm_file")

			if optionIndex == 4 or self.children["filteringEnabled"]:#Graphics-Options
					self.gfxRadioGroups = {}
					def _bind_group(prefix, count, getter, setter):
						btns = []
						for i in range(count):
							b = GetObject("%s_%d" % (prefix, i))
							b.SAFE_SetEvent(self.__OnClickGfxOption, prefix, i, setter)
							btns.append(b)
						self.gfxRadioGroups[prefix] = (btns, getter)

					if hasattr(systemSetting, "GetGfxProfile"):
						_bind_group("gfx_profile", 3, systemSetting.GetGfxProfile, systemSetting.SetGfxProfile)
						_bind_group("gfx_sky", 4, systemSetting.GetGfxSky, systemSetting.SetGfxSky)
						_bind_group("gfx_skyfog", 2, systemSetting.IsGfxSkyFog, systemSetting.SetGfxSkyFog)
						_bind_group("gfx_view", 3, systemSetting.GetGfxViewDistance, systemSetting.SetGfxViewDistance)
						_bind_group("gfx_godrays", 3, systemSetting.GetGfxGodrays, systemSetting.SetGfxGodrays)
						_bind_group("gfx_bloom", 3, systemSetting.GetGfxBloom, systemSetting.SetGfxBloom)
						_bind_group("gfx_aces", 3, systemSetting.GetGfxColorGrading, systemSetting.SetGfxColorGrading)
						_bind_group("gfx_shadow", 4, systemSetting.GetGfxShadowQuality, systemSetting.SetGfxShadowQuality)
						_bind_group("gfx_rim", 2, systemSetting.IsGfxRimLight, systemSetting.SetGfxRimLight)
						_bind_group("gfx_dof", 2, systemSetting.GetGfxDoF, systemSetting.SetGfxDoF)
						_bind_group("gfx_aniso", 4, systemSetting.GetGfxAniso, systemSetting.SetGfxAniso)
						_bind_group("gfx_sharpen", 3, systemSetting.GetGfxSharpen, systemSetting.SetGfxSharpen)
						_bind_group("gfx_water", 2, systemSetting.GetGfxWater, systemSetting.SetGfxWater)
						_bind_group("gfx_wind", 2, systemSetting.IsGfxWind, systemSetting.SetGfxWind)
						_bind_group("gfx_msaa", 3, systemSetting.GetGfxMSAA, systemSetting.SetGfxMSAA)
						if hasattr(systemSetting, "GetGfxWeather"):
							_bind_group("gfx_weather", 2, systemSetting.GetGfxWeather, systemSetting.SetGfxWeather)
							_bind_group("gfx_heightfog", 2, systemSetting.IsGfxHeightFog, systemSetting.SetGfxHeightFog)
							_bind_group("gfx_fxaa", 2, systemSetting.IsGfxFXAA, systemSetting.SetGfxFXAA)
							_bind_group("gfx_ssao", 2, systemSetting.IsGfxSSAO, systemSetting.SetGfxSSAO)
							_bind_group("gfx_pointlights", 2, systemSetting.IsGfxPointLights, systemSetting.SetGfxPointLights)
						if hasattr(systemSetting, "GetFPSLimit"):
							self.fpsLimitValues = (60, 144, 240, 0)
							self.fpsLimitButtons = []
							for i, val in enumerate(self.fpsLimitValues):
								b = GetObject("gfx_fps_%d" % i)
								b.SAFE_SetEvent(self.__OnClickFPSLimit, val)
								self.fpsLimitButtons.append(b)
						self.RefreshGraphicsOptions()
						self.UpdateScrollBar()
		except Exception as msg:
			dbg.TraceError("LoadCategoryOptions : %s" % (msg))

	# Dont Touch #
	def GetCurrentWindow(self):
		if ("optionType" in self.children):
			optionType = self.children["optionType"]
			if ("filteringEnabled" in self.children):
				if self.children["filteringEnabled"]:
					return self.children["filteredWindow"]
				else:
					if ("optionWindow%d"%(optionType) in self.children):
						return self.children["optionWindow%d"%(optionType)]
		return None
	def GetCurrentScrollBar(self):
		window = self.GetCurrentWindow()
		if window != None:
			return window.scrollBar
		return None
	def OnMouseWheel(self, nLen):
		scrollBar = self.GetCurrentScrollBar()
		if scrollBar:
			if scrollBar.IsShow():
				if nLen > 0:
					scrollBar.OnUp()
				else:
					scrollBar.OnDown()
				return True
		return False

	def OnMouseWheelCategories(self, nLen):
		scrollBar = self.scrollBar2
		if scrollBar:
			if scrollBar.IsShow():
				if nLen > 0:
					scrollBar.OnUp()
				else:
					scrollBar.OnDown()
				return True
		return False		

	def GoToSubcategory(self, subcategoryName):
		if not self.scrollbar_is_show:
			return
		window = self.GetCurrentWindow()
		if window is None:
			return

		scrollBar = window.scrollBar
		if scrollBar is None:
			return

		scriptChildrens = window.Children
		if len(scriptChildrens) == 0:
			return
		elementDictionary = window.ElementDictionary
		scrollStep = 0.3 
		maxScroll = 1.0   
		minScroll = 0.0  

		for childName, child in elementDictionary.items():
			if childName.startswith("title_"):
				if child.GetText() == subcategoryName:
					while True:
						child_y = child.GetGlobalPosition()[1] - window.GetGlobalPosition()[1]
						if child_y > 10:
							currentScroll = scrollBar.GetPos()
							newScroll = min(currentScroll + scrollStep, maxScroll)
							if newScroll == currentScroll:
								break
							scrollBar.SetPos(newScroll)
							self.UpdateScrollBar()
						elif child_y < 8:
							currentScroll = scrollBar.GetPos()
							newScroll = min(currentScroll - scrollStep, minScroll)
							if newScroll == currentScroll:
								break
							scrollBar.SetPos(newScroll)
							self.UpdateScrollBar()
						else:
							break

	def UpdateScrollBar(self):
		window = self.GetCurrentWindow()
		if window == None:
			return
		scrollBar = window.scrollBar
		if scrollBar == None:
			return
		scriptChildrens = window.Children
		if len(scriptChildrens) == 0:
			return

		windowHeight = window.GetHeight()

		screenSize = 0
		for child in scriptChildrens:
			(_cx, _cy) = getattr(child, "exPos", child.GetLocalPosition())
			childHeight = _cy + child.GetHeight()
			if childHeight > screenSize:
				screenSize=childHeight

		if ("filteringEnabled" in self.children):
			if self.children["filteringEnabled"]:
				if ("filteredWindowHeight" in self.children):
					screenSize = self.children["filteredWindowHeight"]

		if screenSize > windowHeight:
			scrollLen = screenSize-windowHeight
			basePos = int(scrollBar.GetPos()*scrollLen)
			for child in scriptChildrens:
				(_x,_y) = getattr(child, "exPos", child.GetLocalPosition())
				child.SetPosition(_x,_y-basePos)

			scrollBar.SetMiddleBarSize(float(windowHeight-(self.search_bg.GetHeight() + 10))/float(screenSize))
			scrollBar.Show()
			self.scrollbar_is_show = True
		else:
			scrollBar.Hide()
			self.scrollbar_is_show = False

		_wy = window.GetGlobalPosition()[1]
		elementDictionary = window.ElementDictionary
		for childName, child in elementDictionary.items():
			(_x,_y) = child.GetGlobalPosition()
			childHeight = child.GetHeight()
			textLines = []
			images = []
			if isinstance(child, ui.ExpandedImageBox):
				images.append(child)
			elif isinstance(child, ui.TextLine):
				textLines.append(child)
			elif isinstance(child, (ui.ToggleButton, ui.RadioButton, ui.Button)):
				if getattr(child, "ButtonText", None) != None:
					textLines.append(child.ButtonText)
				images.append(child)
			elif isinstance(child, ui.SliderBar):
				if child.backGroundImage != None:
					images.append(child.backGroundImage)
				if child.cursor != None:
					images.append(child.cursor)
			elif isinstance(child, ui.SliderBar_AdvancedGameOptions):
				if child.backGroundImage != None:
					images.append(child.backGroundImage)
				if child.cursor != None:
					images.append(child.cursor)			
				if child.percentage != None:
					textLines.append(child.percentage)		

			for childItem in textLines:
				if _y < _wy:
					if childItem.IsShow():
						childItem.Hide()
				elif _y > (_wy+windowHeight-20):
					if childItem.IsShow():
						childItem.Hide()
				else:
					if not childItem.IsShow():
						childItem.Show()

			for childItem in images:
				if _y + childHeight <= _wy or _y >= (_wy + windowHeight - 4):
					if childItem.IsShow():
						childItem.Hide()
				else:
					if not childItem.IsShow():
						childItem.Show()
					if _y < _wy:
						childItem.SetRenderingRect(0, ui.calculateRect(childHeight - abs(_y - _wy), childHeight), 0, 0)
					elif _y + childHeight > (_wy + windowHeight - 4):
						calculate = (_wy + windowHeight - 4) - (_y + childHeight)
						if calculate == 0:
							childItem.SetRenderingRect(0, 0, 0, 0)
						else:
							f = ui.calculateRect(childHeight - abs(calculate), childHeight)
							childItem.SetRenderingRect(0, 0, 0, f)
					else:
						childItem.SetRenderingRect(0, 0, 0, 0)
	# Dont Touch #

	# PvP - Mode
	def __SetPeacePKMode(self):
		self.__SetPKMode(player.PK_MODE_PEACE)
	def __SetPKMode(self, mode):
		for btn in self.pvpModeButtonDict.values():
			btn.SetUp()
		if (mode in self.pvpModeButtonDict):
			self.pvpModeButtonDict[mode].Down()
	def __CheckPvPProtectedLevelPlayer(self):
		if player.GetStatus(player.LEVEL)<constInfo.PVPMODE_PROTECTED_LEVEL:
			self.__SetPeacePKMode()
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_PROTECT % (constInfo.PVPMODE_PROTECTED_LEVEL))
			return True
		return False
	def __RefreshPVPButtonList(self):
		self.__SetPKMode(player.GetPKMode())
	def __OnClickPvPModePeaceButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 0", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)
	def __OnClickPvPModeRevengeButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 1", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)
	def __OnClickPvPModeFreeButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 2", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)
	def __OnClickPvPModeGuildButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if 0 == player.GetGuildID():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_CANNOT_SET_GUILD_MODE)
			return
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 4", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)
	def OnChangePKMode(self):
		self.__RefreshPVPButtonList()
	# PvP - Mode

	# Block - Mode
	def RefreshBlock(self):
		global blockMode
		for i in range(len(self.blockButtonList)):
			if 0 != (blockMode & (1 << i)):
				self.blockButtonList[i].Down()
			else:
				self.blockButtonList[i].SetUp()
	def OnBlockMode(self, mode):
		global blockMode
		blockMode = mode
		self.RefreshBlock()
	def __OnClickBlockExchangeButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_EXCHANGE))

	def __OnClickBlockPartyButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_PARTY))
	def __OnClickBlockGuildButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_GUILD))
	def __OnClickBlockWhisperButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_WHISPER))
	def __OnClickBlockFriendButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_FRIEND))
	def __OnClickBlockPartyRequest(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_PARTY_REQUEST))
	# Block - Mode

	# Chat - Mode
	def RefreshViewChat(self):
		if not systemSetting.IsViewChat():
			self.viewChatButtonList.Down()
			self.viewChatButtonList.SetUp()
		else:
			self.viewChatButtonList.SetUp()
			self.viewChatButtonList.Down()
	def __OnClickViewChat(self):
		systemSetting.SetViewChatFlag(not systemSetting.IsViewChat())
		self.RefreshViewChat()
	# Chat - Mode

	# Name Color - Mode
	def __OnClickNameColorMode(self):
		constInfo.SET_CHRNAME_COLOR_INDEX(not constInfo.GET_CHRNAME_COLOR_INDEX())
		self.RefreshNameColor()
	def RefreshNameColor(self):
		index = constInfo.GET_CHRNAME_COLOR_INDEX()
		self.nameColorModeButtonList[index].Down()
		self.nameColorModeButtonList[not index].SetUp()
	# Name Color - Mode

	# Target Board - Mode
	def RefreshTargetBoard(self):
		index = constInfo.GET_VIEW_OTHER_EMPIRE_PLAYER_TARGET_BOARD()
		self.viewTargetBoardButtonList[index].Down()
		self.viewTargetBoardButtonList[not index].SetUp()
	def __SetTargetBoardViewMode(self):
		constInfo.SET_VIEW_OTHER_EMPIRE_PLAYER_TARGET_BOARD(not constInfo.GET_VIEW_OTHER_EMPIRE_PLAYER_TARGET_BOARD())
		self.RefreshTargetBoard()
	# Target Board - Mode

	# Show Always Name - Mode
	def RefreshAlwaysShowName(self):
		index = systemSetting.IsAlwaysShowName()
		self.alwaysShowNameButtonList[index].SetUp()
		self.alwaysShowNameButtonList[not index].Down()
	def __OnClickAlwaysShowName(self):
		systemSetting.SetAlwaysShowNameFlag(not systemSetting.IsAlwaysShowName())
		self.RefreshAlwaysShowName()
	# Show Always Name - Mode

	# Show Damage - Mode
	def RefreshShowDamage(self):
		if systemSetting.IsShowDamage():
			self.showDamageButtonList.Down()
			self.showDamageButtonList.SetUp()
		else:
			self.showDamageButtonList.SetUp()
			self.showDamageButtonList.Down()		
	def __OnClickShowDamage(self):
		systemSetting.SetShowDamageFlag(not systemSetting.IsShowDamage())
		self.RefreshShowDamage()
	# Show Damage - Mode

	def RefreshExtraAlwaysShowName(self):
		if systemSetting.IsAlwaysShowName():
			self.extraAlwaysShowNameBtn.Down()
		else:
			self.extraAlwaysShowNameBtn.SetUp()
	def __OnClickExtraAlwaysShowName(self):
		systemSetting.SetAlwaysShowNameFlag(not systemSetting.IsAlwaysShowName())
		self.RefreshExtraAlwaysShowName()

	def RefreshExtraShowSalesText(self):
		if systemSetting.IsShowSalesText():
			self.extraShowSalesTextBtn.Down()
		else:
			self.extraShowSalesTextBtn.SetUp()
	def __OnClickExtraShowSalesText(self):
		systemSetting.SetShowSalesTextFlag(not systemSetting.IsShowSalesText())
		self.RefreshExtraShowSalesText()

	def RefreshBLEffects(self):
		if not hasattr(systemSetting, "GetBLEffectOption"):
			return
		if systemSetting.GetBLEffectOption(0):
			self.extraBuffEffectBtn.Down()
		else:
			self.extraBuffEffectBtn.SetUp()
		if systemSetting.GetBLEffectOption(1):
			self.extraSkillEffectBtn.Down()
		else:
			self.extraSkillEffectBtn.SetUp()
	def __OnClickBLEffect(self, idx):
		if not hasattr(systemSetting, "GetBLEffectOption"):
			return
		systemSetting.SetBLEffectOption(idx, not systemSetting.GetBLEffectOption(idx))
		self.RefreshBLEffects()

	# Sales Text - Mode
	def __OnClickSalesText(self):
		systemSetting.SetShowSalesTextFlag(not systemSetting.IsShowSalesText())
		self.RefreshShowSalesText()
	def RefreshShowSalesText(self):
		index = systemSetting.IsShowSalesText()
		self.showsalesTextButtonList[index].Down()
		self.showsalesTextButtonList[not index].SetUp()
	# Sales Text - Mode


	# Sound - Mode
	def OnChangeSoundVolume(self):
		pos = self.ctrlSoundVolume.GetSliderPos()
		snd.SetSoundVolume(pos)
		systemSetting.SetSoundVolume(pos)
	# Sound - Mode

	# Music - Mode
	def OnChangeMusicVolume(self):
		pos = self.ctrlMusicVolume.GetSliderPos()
		snd.SetMusicVolume(pos)
		systemSetting.SetMusicVolume(pos)
	def __OnChangeMusic(self, fileName):
		self.selectMusicFile.SetText(fileName[:MUSIC_FILENAME_MAX_LEN])
		if musicInfo.fieldMusic != "":
			snd.FadeOutMusic("BGM/"+ musicInfo.fieldMusic)
		if fileName==uiSelectMusic.DEFAULT_THEMA:
			musicInfo.fieldMusic=musicInfo.METIN2THEMA
		else:
			musicInfo.fieldMusic=fileName
		musicInfo.SaveLastPlayFieldMusic()
		if musicInfo.fieldMusic != "":
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)
	def __OnClickChangeMusicButton(self):
		self.selectMusicButton.SetUp()
		if not self.musicListDlg:
			self.musicListDlg=uiSelectMusic.FileListDialog()
			self.musicListDlg.SAFE_SetSelectEvent(self.__OnChangeMusic)
		self.musicListDlg.Open()
	# Music - Mode

	# Camera - Mode
	def RefreshCameraMode(self):
		index = constInfo.GET_CAMERA_MAX_DISTANCE_INDEX()
		self.cameraModeButtonList[index].Down()
		self.cameraModeButtonList[not index].SetUp()
	def __OnClickCameraMode(self):
		constInfo.SET_CAMERA_MAX_DISTANCE_INDEX(not constInfo.GET_CAMERA_MAX_DISTANCE_INDEX())
		self.RefreshCameraMode()
	# Camera - Mode

	# Fog - Mode
	# FOV - Mode
	def OnChangeFOV(self):
		if not getattr(self, "ctrlFOV", None):
			return
		pos = self.ctrlFOV.GetSliderPos()
		fov = 30.0 + (pos * 70.0)
		systemSetting.SetFOV(fov)
	# FOV - Mode
	def RefreshFog(self):
		self.__ClickRadioButton(self.fogModeButtonList, systemSetting.GetFogLevel())
	def __OnClickFog(self, index):
		systemSetting.SetFogLevel(index)
		self.RefreshFog()
	# Fog - Mode

	def RefreshGraphicsOptions(self):
		groups = getattr(self, "gfxRadioGroups", {})
		for prefix, (btns, getter) in groups.items():
			try:
				self.__ClickRadioButton(btns, int(getter()))
			except Exception:
				pass
		if getattr(self, "fpsLimitButtons", None) and hasattr(systemSetting, "GetFPSLimit"):
			try:
				cur = int(systemSetting.GetFPSLimit())
				idx = self.fpsLimitValues.index(cur) if cur in self.fpsLimitValues else 1
				self.__ClickRadioButton(self.fpsLimitButtons, idx)
			except Exception:
				pass

	def __OnClickFPSLimit(self, value):
		try:
			systemSetting.SetFPSLimit(int(value))
			systemSetting.SaveConfig()
		except Exception:
			pass
		self.RefreshGraphicsOptions()

	def __OnClickGfxOption(self, prefix, index, setter):
		try:
			setter(int(index))
			if prefix == "gfx_msaa":
				chat.AppendChat(chat.CHAT_TYPE_INFO, "MSAA degisikligi oyunu yeniden baslattiktan sonra aktif olur.")
		except Exception:
			pass
		self.RefreshGraphicsOptions()

	# Skybox - Mode
	def RefreshSkybox(self):
		btns = getattr(self, "skyboxButtonList", [])
		if btns:
			self.__ClickRadioButton(btns, int(getattr(constInfo, "Night", 0)))
	def __OnClickSkybox(self, index):
		import background
		if index == 0:
			background.SetEnvironmentData(0)
			constInfo.Night = 0
		else:
			envDict = getattr(constInfo, "ENVIRONMENT_SKYBOX_LIST", {})
			path = envDict.get(index)
			if path:
				background.RegisterEnvironmentData(index, path)
				background.SetEnvironmentData(index)
				constInfo.Night = index
		self.RefreshSkybox()
	def RefreshGraphicsOptions(self):
		groups = getattr(self, "gfxRadioGroups", {})
		for prefix, (btns, getter) in groups.items():
			try:
				self.__ClickRadioButton(btns, int(getter()))
			except Exception:
				pass
		if getattr(self, "fpsLimitButtons", None) and hasattr(systemSetting, "GetFPSLimit"):
			try:
				cur = int(systemSetting.GetFPSLimit())
				idx = self.fpsLimitValues.index(cur) if cur in self.fpsLimitValues else 1
				self.__ClickRadioButton(self.fpsLimitButtons, idx)
			except Exception:
				pass

	def __OnClickFPSLimit(self, value):
		try:
			systemSetting.SetFPSLimit(int(value))
			systemSetting.SaveConfig()
		except Exception:
			pass
		self.RefreshGraphicsOptions()

	def __OnClickGfxOption(self, prefix, index, setter):
		try:
			setter(int(index))
			if prefix == "gfx_msaa":
				chat.AppendChat(chat.CHAT_TYPE_INFO, "MSAA degisikligi oyunu yeniden baslattiktan sonra aktif olur.")
		except Exception:
			pass
		self.RefreshGraphicsOptions()

	# Skybox - Mode

class ScrollBarNew(ui.Window):
	SCROLLBAR_WIDTH = 7
	SCROLL_BTN_XDIST = 1
	SCROLL_BTN_YDIST = 1
	class MiddleBar(ui.DragButton):
		def __init__(self):
			ui.DragButton.__init__(self)
			self.AddFlag("movable")
			self.SetWindowName("scrollbar_middlebar")
		def MakeImage(self):
			top = ui.ExpandedImageBox()
			top.SetParent(self)
			top.LoadImage(IMG_DIR+"scrollbar/scrollbar_top.tga")
			top.AddFlag("not_pick")
			top.Show()
			topScale = ui.ExpandedImageBox()
			topScale.SetParent(self)
			topScale.SetPosition(0, top.GetHeight())
			topScale.LoadImage(IMG_DIR+"scrollbar/scrollbar_scale.tga")
			topScale.AddFlag("not_pick")
			topScale.Show()
			bottom = ui.ExpandedImageBox()
			bottom.SetParent(self)
			bottom.LoadImage(IMG_DIR+"scrollbar/scrollbar_bottom.tga")
			bottom.AddFlag("not_pick")
			bottom.Show()
			bottomScale = ui.ExpandedImageBox()
			bottomScale.SetParent(self)
			bottomScale.LoadImage(IMG_DIR+"scrollbar/scrollbar_scale.tga")
			bottomScale.AddFlag("not_pick")
			bottomScale.Show()
			middle = ui.ExpandedImageBox()
			middle.SetParent(self)
			middle.LoadImage(IMG_DIR+"scrollbar/scrollbar_mid.tga")
			middle.AddFlag("not_pick")
			middle.Show()
			self.top = top
			self.topScale = topScale
			self.bottom = bottom
			self.bottomScale = bottomScale
			self.middle = middle
		def SetSize(self, height):
			minHeight = self.top.GetHeight() + self.bottom.GetHeight() + self.middle.GetHeight()
			height = max(minHeight, height)
			ui.DragButton.SetSize(self, 10, height)
			scale = (height - minHeight) / 2 
			extraScale = 0
			if (height - minHeight) % 2 == 1:
				extraScale = 1
			self.topScale.SetRenderingRect(0, 0, 0, scale - 1)
			self.middle.SetPosition(0, self.top.GetHeight() + scale)
			self.bottomScale.SetPosition(0, self.middle.GetBottom())
			self.bottomScale.SetRenderingRect(0, 0, 0, scale - 1 + extraScale)
			self.bottom.SetPosition(0, height - self.bottom.GetHeight())
	def __init__(self):
		ui.Window.__init__(self)
		self.pageSize = 1
		self.curPos = 0.0
		self.eventScroll = None
		self.eventArgs = None
		self.lockFlag = False
		self.CreateScrollBar()
		self.SetScrollBarSize(0)
		self.scrollStep = 0.4
		self.SetWindowName("NONAME_ScrollBar")
	def __del__(self):
		ui.Window.__del__(self)
	def CreateScrollBar(self):
		topImage = ui.ExpandedImageBox()
		topImage.SetParent(self)
		topImage.AddFlag("not_pick")
		topImage.LoadImage(IMG_DIR+"scrollbar/scroll_top.tga")
		topImage.Show()
		bottomImage = ui.ExpandedImageBox()
		bottomImage.SetParent(self)
		bottomImage.AddFlag("not_pick")
		bottomImage.LoadImage(IMG_DIR+"scrollbar/scroll_bottom.tga")
		bottomImage.Show()
		middleImage = ui.ExpandedImageBox()
		middleImage.SetParent(self)
		middleImage.AddFlag("not_pick")
		middleImage.SetPosition(0, topImage.GetHeight())
		middleImage.LoadImage(IMG_DIR+"scrollbar/scroll_mid.tga")
		middleImage.Show()
		self.topImage = topImage
		self.bottomImage = bottomImage
		self.middleImage = middleImage
		middleBar = self.MiddleBar()
		middleBar.SetParent(self)
		middleBar.SetMoveEvent(ui.__mem_func__(self.OnMove))
		middleBar.Show()
		middleBar.MakeImage()
		middleBar.SetSize(12)
		self.middleBar = middleBar
	def Destroy(self):
		self.eventScroll = None
		self.eventArgs = None
	def SetScrollEvent(self, event, *args):
		self.eventScroll = event
		self.eventArgs = args
	def SetMiddleBarSize(self, pageScale):
		self.middleBar.SetSize(int(pageScale * float(self.GetHeight() - (self.SCROLL_BTN_YDIST*2))))
		realHeight = self.GetHeight() - (self.SCROLL_BTN_YDIST*2) - self.middleBar.GetHeight()
		self.pageSize = realHeight

	def SetScrollBarSize(self, height):
		self.SetSize(self.SCROLLBAR_WIDTH, height)
		self.pageSize = height - self.SCROLL_BTN_YDIST*2 - self.middleBar.GetHeight()
		middleImageScale = float((height - self.SCROLL_BTN_YDIST*2) - self.middleImage.GetHeight()) / float(self.middleImage.GetHeight())
		self.middleImage.SetRenderingRect(0, 0, 0, middleImageScale)
		self.bottomImage.SetPosition(0, height - self.bottomImage.GetHeight())
		self.middleBar.SetRestrictMovementArea(self.SCROLL_BTN_XDIST, self.SCROLL_BTN_YDIST, \
			self.middleBar.GetWidth(), height - self.SCROLL_BTN_YDIST * 2)
		self.middleBar.SetPosition(self.SCROLL_BTN_XDIST, self.SCROLL_BTN_YDIST)
	def SetScrollStep(self, step):
		self.scrollStep = step
	def OnUp(self):
		self.SetPos(self.curPos-self.scrollStep)
	def OnDown(self):
		self.SetPos(self.curPos+self.scrollStep)
	def GetScrollStep(self):
		return self.scrollStep
	def GetPos(self):
		return self.curPos
	def OnUp(self):
		self.SetPos(self.curPos-self.scrollStep)
	def OnDown(self):
		self.SetPos(self.curPos+self.scrollStep)
	def SetPos(self, pos, moveEvent = True):
		pos = max(0.0, pos)
		pos = min(1.0, pos)
		newPos = float(self.pageSize) * pos
		self.middleBar.SetPosition(self.SCROLL_BTN_XDIST, int(newPos) + self.SCROLL_BTN_YDIST)
		if moveEvent == True:
			self.OnMove()
	def OnMove(self):
		if self.lockFlag:
			return
		if 0 == self.pageSize:
			return
		(xLocal, yLocal) = self.middleBar.GetLocalPosition()
		self.curPos = float(yLocal - self.SCROLL_BTN_YDIST) / float(self.pageSize)
		if self.eventScroll:
			self.eventScroll(*self.eventArgs)
	def OnMouseLeftButtonDown(self):
		(xMouseLocalPosition, yMouseLocalPosition) = self.GetMouseLocalPosition()
		newPos = float(yMouseLocalPosition) / float(self.GetHeight())
		self.SetPos(newPos)
	def LockScroll(self):
		self.lockFlag = True
	def UnlockScroll(self):
		self.lockFlag = False

