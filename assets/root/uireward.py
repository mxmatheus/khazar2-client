import ui
import player
import grp
import wndMgr
import item
import net
import localeInfo

IMG_DIR = "d:/ymir work/ui/game/reward_info/"
IMG_ICON_DIR = "d:/ymir work/ui/game/reward_info/icons/"

def _loc(key, fallback):
	return getattr(localeInfo, key, fallback)

reward_info = {
	player.REWARD_LVL_75:          [_loc("REWARD_LVL_75", "İlk 75. Seviye"),             "lvl_115",          [[80016, 2]]],
	player.REWARD_LVL_90:          [_loc("REWARD_LVL_90", "İlk 90. Seviye"),             "pet_115",          [[80016, 5]]],
	player.REWARD_LVL_105:         [_loc("REWARD_LVL_105", "İlk 105. Seviye"),           "lvl_120",          [[80014, 5], [80016, 5]]],
	player.REWARD_LUCIFER:         [_loc("REWARD_LUCIFER", "İlk Lusifer"),               "thranduil",        [[80016, 2]]],
	player.REWARD_BARONES:         [_loc("REWARD_BARONES", "İlk Barones"),               "hydra",            [[80016, 2]]],
	player.REWARD_AZRAEL:          [_loc("REWARD_AZRAEL", "İlk Catacomb Azrail"),        "112_bio",          [[80016, 3]]],
	player.REWARD_BERAN:           [_loc("REWARD_BERAN", "İlk Beran-Setaou"),            "crystal_dragon",   [[80016, 3], [80014, 2]]],
	player.REWARD_RAZADOR:         [_loc("REWARD_RAZADOR", "İlk Razador"),               "element",          [[80014, 3]]],
	player.REWARD_NEMERE:          [_loc("REWARD_NEMERE", "İlk Nemere"),                 "aura",             [[80014, 3]]],
	player.REWARD_BATTLEPASS:      [_loc("REWARD_BATTLEPASS", "İlk BattlePass Tamamlayan"), "battlepass",    [[80014, 5], [80016, 5]]],
	player.REWARD_BIOLOGIST_94:    [_loc("REWARD_BIOLOGIST_94", "İlk 94 Biyolog Görevi"), "120_bio",         [[80016, 3]]],
	player.REWARD_AVERAGE:         [_loc("REWARD_AVERAGE", "İlk %50+ Ortalama Zarar"),   "average",          [[80016, 3]]],
	player.REWARD_LEGENDARY_SKILL: [_loc("REWARD_LEGENDARY_SKILL", "İlk P Beceri"),      "legendary_skill",  [[80016, 2]]],
	player.REWARD_METIN_10K:       [_loc("REWARD_METIN_10K", "İlk 10.000 Metin Taşı"),   "inventory_slot",   [[80014, 3], [80016, 3]]],
	player.REWARD_LEADER_SHIP:     [_loc("REWARD_LEADER_SHIP", "İlk Liderlik P"),        "leadership",       [[80016, 2]]],
}


class ScrollBar(ui.Window):
	SCROLLBAR_WIDTH = 8
	SCROLL_BTN_XDIST = 0
	SCROLL_BTN_YDIST = 5

	class MiddleBar(ui.DragButton):
		def __init__(self):
			ui.DragButton.__init__(self)
			self.AddFlag("movable")
			self.SetWindowName("scrollbar_middlebar")

		def MakeImage(self):
			top = ui.ExpandedImageBox()
			top.SetParent(self)
			top.LoadImage(IMG_DIR + "scroll_bar.tga")
			top.AddFlag("not_pick")
			top.Show()

			bottom = ui.ExpandedImageBox()
			bottom.SetParent(self)
			bottom.LoadImage(IMG_DIR + "scroll_bar.tga")
			bottom.AddFlag("not_pick")
			bottom.Show()

			middle = ui.ExpandedImageBox()
			middle.SetParent(self)
			middle.LoadImage(IMG_DIR + "scroll_bar.tga")
			middle.AddFlag("not_pick")
			middle.Show()

			self.top = top
			self.bottom = bottom
			self.middle = middle

		def SetSize(self, height):
			minHeight = self.top.GetHeight() + self.bottom.GetHeight() + self.middle.GetHeight()
			height = max(minHeight, height)
			ui.DragButton.SetSize(self, 9, height)
			scale = (height - minHeight) // 2
			self.middle.SetPosition(0, self.top.GetHeight() + scale)
			self.bottom.SetPosition(0, height - self.bottom.GetHeight())

	def __init__(self):
		ui.Window.__init__(self)
		self.pageSize = 1
		self.curPos = 0.0
		self.eventScroll = None
		self.eventArgs = ()
		self.lockFlag = False
		self.CreateScrollBar()
		self.SetScrollBarSize(0)
		self.scrollStep = 0.03
		self.SetWindowName("NONAME_ScrollBar")

	def __del__(self):
		ui.Window.__del__(self)

	def CreateScrollBar(self):
		topImage = ui.ExpandedImageBox()
		topImage.SetParent(self)
		topImage.AddFlag("not_pick")
		topImage.LoadImage(IMG_DIR + "scrollbar_top.tga")
		topImage.Show()

		bottomImage = ui.ExpandedImageBox()
		bottomImage.SetParent(self)
		bottomImage.AddFlag("not_pick")
		bottomImage.LoadImage(IMG_DIR + "scrollbar_buttom.tga")
		bottomImage.Show()

		middleImage = ui.ExpandedImageBox()
		middleImage.SetParent(self)
		middleImage.AddFlag("not_pick")
		middleImage.SetPosition(0, topImage.GetHeight())
		middleImage.LoadImage(IMG_DIR + "scrollbar_mid.tga")
		middleImage.Show()

		self.topImage = topImage
		self.bottomImage = bottomImage
		self.middleImage = middleImage

		middleBar = self.MiddleBar()
		middleBar.SetParent(self)
		middleBar.SetMoveEvent(ui.__mem_func__(self.OnMove))
		middleBar.Show()
		middleBar.MakeImage()
		middleBar.SetSize(0)
		self.middleBar = middleBar

	def Destroy(self):
		self.eventScroll = None
		self.eventArgs = ()

	def SetScrollEvent(self, event, *args):
		self.eventScroll = event
		self.eventArgs = args

	def SetMiddleBarSize(self, pageScale):
		self.middleBar.SetSize(int(pageScale * float(self.GetHeight() - self.SCROLL_BTN_YDIST * 2)))
		self.pageSize = self.GetHeight() - self.SCROLL_BTN_YDIST * 2 - self.middleBar.GetHeight()

	def SetScrollBarSize(self, height):
		self.SetSize(self.SCROLLBAR_WIDTH, height)
		self.pageSize = height - self.SCROLL_BTN_YDIST * 2 - self.middleBar.GetHeight()
		mh = float(max(1, self.middleImage.GetHeight()))
		middleImageScale = float((height - self.SCROLL_BTN_YDIST * 2) - self.middleImage.GetHeight()) / mh
		self.middleImage.SetRenderingRect(0, 0, 0, middleImageScale)
		self.bottomImage.SetPosition(0, height - self.bottomImage.GetHeight())
		self.middleBar.SetRestrictMovementArea(self.SCROLL_BTN_XDIST, self.SCROLL_BTN_YDIST, self.middleBar.GetWidth(), height - self.SCROLL_BTN_YDIST * 2)
		self.middleBar.SetPosition(self.SCROLL_BTN_XDIST, self.SCROLL_BTN_YDIST)

	def SetScrollStep(self, step):
		self.scrollStep = step

	def GetScrollStep(self):
		return self.scrollStep

	def GetPos(self):
		return self.curPos

	def OnUp(self):
		self.SetPos(self.curPos - self.scrollStep)

	def OnDown(self):
		self.SetPos(self.curPos + self.scrollStep)

	def SetPos(self, pos, moveEvent=True):
		pos = max(0.0, min(1.0, pos))
		newPos = float(self.pageSize) * pos
		self.middleBar.SetPosition(self.SCROLL_BTN_XDIST, int(newPos) + self.SCROLL_BTN_YDIST)
		if moveEvent:
			self.OnMove()

	def OnMove(self):
		if self.lockFlag or 0 == self.pageSize:
			return
		(xLocal, yLocal) = self.middleBar.GetLocalPosition()
		self.curPos = float(yLocal - self.SCROLL_BTN_YDIST) / float(self.pageSize)
		if self.eventScroll:
			self.eventScroll(*self.eventArgs)

	def OnMouseLeftButtonDown(self):
		(xMouseLocalPosition, yMouseLocalPosition) = self.GetMouseLocalPosition()
		newPos = float(yMouseLocalPosition) / float(max(1, self.GetHeight()))
		self.SetPos(newPos)

	def LockScroll(self):
		self.lockFlag = True

	def UnlockScroll(self):
		self.lockFlag = False


class Grid:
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
			for col in range(width):
				self.grid[start + col] = True
		return True

	def is_empty(self, pos, width, height):
		if pos < 0:
			return False
		row = pos // self.width
		if (row + height) > self.height:
			return False
		if (pos + width) > ((row * self.width) + self.width):
			return False
		for r in range(height):
			start = pos + (r * self.width)
			for col in range(width):
				if self.grid[start + col]:
					return False
		return True

	def reset(self):
		self.grid = [False] * (self.width * self.height)


class RewardWindow(ui.BoardWithTitleBar):

	class RewardItem(ui.ImageBox):
		def __init__(self, tooltipItem=None):
			ui.ImageBox.__init__(self)
			self.tooltipItem = tooltipItem
			self.LoadImage(IMG_DIR + "item.tga")
			self.children = {}
			self.rewardIndex = 0
			self.slotItems = {}

		def Destroy(self):
			self.children = {}
			self.rewardIndex = 0
			self.slotItems = {}
			self.tooltipItem = None

		def __del__(self):
			ui.ImageBox.__del__(self)

		def LoadReward(self, rewardIndex, rewardData):
			self.rewardIndex = rewardIndex

			rewardImage = ui.ImageBox()
			rewardImage.SetParent(self)
			rewardImage.LoadImage(IMG_ICON_DIR + rewardData[1] + ".tga")
			rewardImage.Show()
			self.children["rewardImage"] = rewardImage

			rewardName = ui.TextLine()
			rewardName.SetParent(self)
			rewardName.SetHorizontalAlignLeft()
			rewardName.SetText(rewardData[0])
			rewardName.SetPosition(95, 55)
			rewardName.SetPackedFontColor(grp.GenerateColor(0.9, 0.4745, 0.4627, 1.0))
			rewardName.Show()
			self.children["rewardName"] = rewardName

			grid = Grid(3, 2)
			rewardItems = ui.GridSlotWindow()
			rewardItems.SetParent(self)
			rewardItems.SetPosition(345, 9)
			rewardItems.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			rewardItems.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
			rewardItems.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))
			rewardItems.ArrangeSlot(0, 3, 2, 32, 32, 0, 0)
			rewardItems.SetSlotBaseImage("d:/ymir work/ui/public/Slot_Base.sub", 1.0, 1.0, 1.0, 1.0)

			self.slotItems = {}
			for rewardItem in rewardData[2]:
				itemVnum, itemCount = rewardItem[0], rewardItem[1]
				item.SelectItem(itemVnum)
				width, height = item.GetItemSize()
				pos = grid.find_blank(width, height)
				if pos >= 0:
					grid.put(pos, width, height)
					rewardItems.SetItemSlot(pos, itemVnum, itemCount)
					self.slotItems[pos] = itemVnum
			rewardItems.RefreshSlot()
			rewardItems.Show()
			self.children["rewardItems"] = rewardItems

		def OverInItem(self, index):
			if self.tooltipItem and index in self.slotItems:
				self.tooltipItem.SetItemToolTip(self.slotItems[index])

		def OverOutItem(self):
			if self.tooltipItem:
				self.tooltipItem.HideToolTip()

		def SetRewardPlayer(self, playerName):
			if "rewardPlayer" not in self.children:
				rewardPlayer = ui.TextLine()
				rewardPlayer.SetParent(self)
				rewardPlayer.SetHorizontalAlignLeft()
				self.children["rewardPlayer"] = rewardPlayer
			else:
				rewardPlayer = self.children["rewardPlayer"]

			if player.GetName() == playerName:
				rewardPlayer.SetPackedFontColor(grp.GenerateColor(0.5411, 0.7254, 0.5568, 1.0))
			else:
				rewardPlayer.SetPackedFontColor(grp.GenerateColor(1.0, 0.9, 0.65, 1.0))
			rewardPlayer.SetText(playerName)
			rewardPlayer.SetPosition(95, 18)
			rewardPlayer.Show()

	def __init__(self, tooltipItem=None):
		ui.BoardWithTitleBar.__init__(self)
		self.tooltipItem = tooltipItem
		self.ListBox = None
		self.boardImage = None
		self.scrollBar = None
		self.isFirstOpen = False
		self.LoadWindow()

	def __del__(self):
		ui.BoardWithTitleBar.__del__(self)

	def Destroy(self):
		if self.scrollBar:
			self.scrollBar.Destroy()
		if self.ListBox:
			self.ListBox.RemoveAllItems()
		self.ListBox = None
		self.boardImage = None
		self.scrollBar = None
		self.tooltipItem = None
		self.isFirstOpen = False

	def LoadWindow(self):
		self.SetSize(484, 378)
		self.AddFlag("movable")
		self.AddFlag("attach")
		self.AddFlag("float")
		self.SetTitleName(_loc("REWARD_WINDOW_TITLE", "Sunucu İlkleri"))
		self.SetCloseEvent(self.Close)
		self.SetCenterPosition()

		boardImage = ui.ImageBox()
		boardImage.SetParent(self)
		boardImage.SetPosition(8, 30)
		boardImage.AddFlag("not_pick")
		boardImage.LoadImage(IMG_DIR + "board.tga")
		boardImage.Show()
		self.boardImage = boardImage

		ListBox = ui.ListBoxEx()
		ListBox.SetParent(boardImage)
		ListBox.SetPosition(4, 4)
		ListBox.SetSize(boardImage.GetWidth(), boardImage.GetHeight())
		ListBox.AddFlag("not_pick")
		ListBox.SetViewItemCount(4)
		ListBox.SetItemSize(450, 81)
		ListBox.SetItemStep(83)
		ListBox.Show()
		self.ListBox = ListBox

		scrollBar = ScrollBar()
		scrollBar.SetParent(boardImage)
		scrollBar.SetPosition(460, 0)
		scrollBar.SetScrollBarSize(boardImage.GetHeight())
		scrollBar.Show()
		self.scrollBar = scrollBar

		ListBox.SetScrollBar(scrollBar)
		self.LoadRewards()

	def SetRewardPlayers(self, data):
		if not data:
			return
		for reward in data.split("#"):
			if not reward:
				continue
			parts = reward.split("|")
			if len(parts) == 2:
				try:
					rewardIndex = int(parts[0])
				except ValueError:
					continue
				playerName = parts[1].strip()
				for listboxItem in self.ListBox.itemList:
					if listboxItem.rewardIndex == rewardIndex:
						listboxItem.SetRewardPlayer(playerName)
						break

	def LoadRewards(self):
		for key in sorted(reward_info.keys()):
			rewardItem = self.RewardItem(self.tooltipItem)
			rewardItem.LoadReward(key, reward_info[key])
			self.ListBox.AppendItem(rewardItem)

	def Close(self):
		self.Hide()

	def Open(self):
		if not self.isFirstOpen:
			net.SendChatPacket("/update_reward_data")
			self.isFirstOpen = True
		self.SetTop()
		self.Show()

	def OnPressEscapeKey(self):
		self.Close()
		return True
