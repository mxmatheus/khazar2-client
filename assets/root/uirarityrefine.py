# -*- coding: utf-8 -*-
import ui
import app
import net
import item
import player
import mouseModule
import localeInfo
import uiToolTip
import chat

HERB_VNUMS = (70251, 70252, 70253, 70254)
EVO_PERCENTS = (80, 70, 60, 50, 40)
EVO_COSTS = (5000000, 10000000, 15000000, 20000000, 25000000)
EVO_TITLES = (
	"Evrimsiz",
	"Yaygin Evrim (+10 Saldiri)",
	"Seyrek Evrim (+30 Saldiri)",
	"Nadir Evrim (+50 Saldiri)",
	"Efsane Evrim (+70 Saldiri)",
	"Essiz Evrim (+100 Saldiri)",
)


class RefineRarityWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.tooltipItem = uiToolTip.ItemToolTip()
		self.slotPositionsDict = {}
		self.needitemcount = 0
		self.needmoney = 0
		self.percentage = 0
		self.LoadWindow()
		self.DefaultSettings()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, "UIScript/rarityrefinewindow.py")
		GetObject = self.GetChild
		self.board = GetObject("board")
		self.refineRaritySlot = GetObject("RefineR_Slot")
		self.refineRaritySlot.SetSelectEmptySlotEvent(ui.__mem_func__(self.__OnSelectRaritySlotEmpty))
		self.refineRaritySlot.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnSelectRaritySlot))
		self.refineRaritySlot.SetOverInItemEvent(ui.__mem_func__(self.__OnOverInRaritySlotItem))
		self.refineRaritySlot.SetOverOutItemEvent(ui.__mem_func__(self.__OnOverOutRaritySlotItem))
		self.closebutton = GetObject("CloseButton")
		self.closebutton.SetEvent(ui.__mem_func__(self.Close))
		self.refinebutton = GetObject("RefineR_Change_Button")
		self.refinebutton.SetEvent(ui.__mem_func__(self.OnClickRefineButton))
		self.okbutton = GetObject("RefineR_OK_Button")
		self.okbutton.SetEvent(ui.__mem_func__(self.DefaultSettings))
		self.alertmessage = GetObject("AlertMessage")
		self.evrimtext = GetObject("evrimText")
		self.otbilgitext = GetObject("otBilgiText")
		self.sonuctext = GetObject("AttrChangeResultText")
		self.SetCenterPosition()

	def DefaultSettings(self):
		self.slotPositionsDict = {}
		for i in range(7):
			self.refineRaritySlot.ClearSlot(i)
			self.refineRaritySlot.DeactivateSlot(i)
		self.okbutton.Hide()
		self.refinebutton.Show()
		self.alertmessage.SetText("Evrimlestirmek istedigin silahi ust slota koy.")
		self.evrimtext.SetText("")
		self.otbilgitext.SetText("")
		self.sonuctext.SetText("Sonuc")
		self.needitemcount = 0
		self.needmoney = 0
		self.percentage = 0

	def Open(self):
		self.DefaultSettings()
		self.AutoFillHerbs()
		self.SetTop()
		self.Show()

	def Close(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()
		self.Hide()

	def AutoFillHerbs(self):
		win_types = [player.INVENTORY]
		for name in ("UPGRADE_ITEMS_INVENTORY", "CICEK_INVENTORY"):
			wt = getattr(player, name, None)
			if wt is not None:
				win_types.append(wt)
		for slotIdx, vnum in enumerate(HERB_VNUMS, start=1):
			cnt = player.GetItemCountByVnum(vnum)
			self.refineRaritySlot.SetItemSlot(slotIdx, vnum, cnt if cnt > 0 else 0)
			if cnt > 0:
				found = False
				for wt in win_types:
					max_slots = player.INVENTORY_PAGE_SIZE * 4 if wt == player.INVENTORY else 45 * 4
					for invPos in range(max_slots):
						if player.GetItemIndex(wt, invPos) == vnum:
							self.slotPositionsDict[slotIdx] = (wt, invPos)
							found = True
							break
					if found:
						break
				if not found:
					self.slotPositionsDict[slotIdx] = (player.INVENTORY, -vnum)
			else:
				self.slotPositionsDict[slotIdx] = (player.INVENTORY, -vnum)

	def __UpdateChanceText(self):
		if self.percentage <= 0:
			self.sonuctext.SetText("Sonuc")
			return
		bonus = 0
		if 5 in self.slotPositionsDict:
			t, p = self.slotPositionsDict[5]
			v = player.GetItemIndex(t, p)
			if v == 11113:
				bonus = 15
			elif v == 11114:
				bonus = 30
		if bonus > 0:
			self.sonuctext.SetText("Basari sansi: %%%d + |cff10c100%%%d" % (self.percentage, bonus))
		else:
			self.sonuctext.SetText("Basari sansi: %%%d" % self.percentage)

	def OnClickRefineButton(self):
		if 0 not in self.slotPositionsDict:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Once bir silah yerlestirmelisin.")
			return
		for vnum in HERB_VNUMS:
			if player.GetItemCountByVnum(vnum) < self.needitemcount:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "Yeterli evrim otu bulunamadi.")
				return
		bonus = 0
		if 5 in self.slotPositionsDict:
			t, p = self.slotPositionsDict[5]
			v = player.GetItemIndex(t, p)
			if v == 11113:
				bonus = 15
			elif v == 11114:
				bonus = 30
		_, weaponPos = self.slotPositionsDict[0]
		net.SendChatPacket("/refine_rarity %d %d" % (weaponPos, bonus))

	def OnNeedItem(self, idx):
		chat.AppendChat(chat.CHAT_TYPE_INFO, "Yeterli evrim otu bulunamadi.")

	def OnSuccess(self):
		self.alertmessage.SetText("|cff10c100Evrim basariyla yukseltildi!")
		if 0 in self.slotPositionsDict:
			t, p = self.slotPositionsDict[0]
			v = player.GetItemIndex(t, p)
			if v > 0:
				self.slotPositionsDict[6] = (t, p)
				self.refineRaritySlot.SetItemSlot(6, v, 0)
				self.refineRaritySlot.ActivateSlot(6)
		self.refinebutton.Hide()
		self.okbutton.Show()

	def OnFail(self):
		self.alertmessage.SetText("|cffff4444Evrim basarisiz oldu.")
		self.refinebutton.Hide()
		self.okbutton.Show()

	def __OnOverInRaritySlotItem(self, slotIndex):
		if slotIndex not in self.slotPositionsDict:
			return
		invenType, invenPos = self.slotPositionsDict[slotIndex]
		if invenPos < 0:
			self.tooltipItem.SetItemToolTip(-invenPos)
			return
		self.tooltipItem.SetInventoryItem(invenPos, invenType)

	def __OnOverOutRaritySlotItem(self):
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def __OnSelectRaritySlotEmpty(self, selectedSlotPos):
		if not mouseModule.mouseController.isAttached():
			return
		attachedSlotType = mouseModule.mouseController.GetAttachedType()
		attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
		if player.SLOT_TYPE_INVENTORY != attachedSlotType:
			mouseModule.mouseController.DeattachObject()
			return
		attachedInvenType = player.SlotTypeToInvenType(attachedSlotType)
		itemIndex = player.GetItemIndex(attachedInvenType, attachedSlotPos)
		itemCount = player.GetItemCountByVnum(itemIndex)

		if selectedSlotPos == 5 and itemIndex in (11113, 11114):
			self.slotPositionsDict[5] = (attachedInvenType, attachedSlotPos)
			self.refineRaritySlot.SetItemSlot(5, itemIndex, itemCount)
			self.__UpdateChanceText()
		elif selectedSlotPos in (1, 2, 3, 4) and itemIndex in HERB_VNUMS:
			self.slotPositionsDict[selectedSlotPos] = (attachedInvenType, attachedSlotPos)
			self.refineRaritySlot.SetItemSlot(selectedSlotPos, itemIndex, itemCount)
		elif selectedSlotPos == 0:
			item.SelectItem(itemIndex)
			if item.GetItemType() != item.ITEM_TYPE_WEAPON:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "Bu slota yalnizca silah koyabilirsin.")
				mouseModule.mouseController.DeattachObject()
				return
			evo = player.GetItemEvolution(attachedInvenType, attachedSlotPos) if getattr(app, "SILAH_EVRIM_SISTEMI", 0) else 0
			if evo >= 5:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "Bu silah zaten maksimum evrim seviyesinde.")
				mouseModule.mouseController.DeattachObject()
				return
			self.slotPositionsDict[0] = (attachedInvenType, attachedSlotPos)
			self.refineRaritySlot.SetItemSlot(0, itemIndex, 0)
			self.needitemcount = evo + 1
			self.needmoney = EVO_COSTS[evo]
			self.percentage = EVO_PERCENTS[evo]
			self.evrimtext.SetText(EVO_TITLES[evo])
			self.otbilgitext.SetText("%d'er adet / %s" % (self.needitemcount, localeInfo.NumberToMoneyString(self.needmoney)))
			self.alertmessage.SetText("|cfffb6500Evrim Isle butonuna tiklayarak evrim yukselt!")
			self.__UpdateChanceText()
		mouseModule.mouseController.DeattachObject()

	def __OnSelectRaritySlot(self, selectedSlotPos):
		if mouseModule.mouseController.isAttached() or selectedSlotPos == 6:
			return
		if selectedSlotPos in self.slotPositionsDict:
			del self.slotPositionsDict[selectedSlotPos]
		self.refineRaritySlot.ClearSlot(selectedSlotPos)
		if selectedSlotPos == 0:
			self.evrimtext.SetText("")
			self.otbilgitext.SetText("")
			self.alertmessage.SetText("Evrimlestirmek istedigin silahi ust slota koy.")
			self.percentage = 0
		self.__UpdateChanceText()

	def OnPressEscapeKey(self):
		self.Close()
		return True
