import ui, net, uiToolTip, nonplayer
import localeInfo

class BattlePassWindow(ui.ScriptWindow):
    def __init__(self):
        super(BattlePassWindow, self).__init__()
        self.Initialize()
        self.LoadWindow()

    def __del__(self):
        super(BattlePassWindow, self).__del__()

    def Destroy(self):
        self.ClearDictionary()

    def Open(self):
        self.SetTop()
        self.SetCenterPosition()
        self.Show()
        if not self.isLoad:
            self.EnableRefreshSymbol()
            net.SendBattlePassOpenPacket()
            self.isLoad = True
        else:
            self.LoadMissions()

    def Close(self):
        self.Hide()
        for btn in self.MissionContainer.itemList:
            btn.Close()

    def OnPressEscapeKey(self):
        self.Close()
        return True

    def Initialize(self):
        self.missionsList = []
        self.selectedIndex = 0
        self.MissionContainer = None
        self.isLoad = False

    def LoadWindow(self):
        try:
            ui.PythonScriptLoader().LoadScriptFile(self, "uiscript/newbattlepass.py")
        except:
            import exception
            exception.Abort("BattlePassWindow.LoadWindow.LoadObject")
        try:
            self.GetChild("TitleBar").SetCloseEvent(self.Close)
            self.MissionContainer = self.GetChild("Log_Container")
            self.RefreshSymbol = self.GetChild("RefreshSymbol")
            self.status_text = self.GetChild("mission_text_0")
            self.scrollbar = self.GetChild("LogScrollBar")
            self.affect_text_list = [self.GetChild("mission_text_%d" % i) for i in range(4, 7)]
            self.desc_text_list = [self.GetChild("mission_text_%d" % i) for i in range(1, 4)]
        except:
            import exception
            exception.Abort("BattlePassWindow.LoadWindow.BindObject")

        self.MissionContainer.SetItemStep(45)
        self.MissionContainer.SetItemSize(290 + 40, 250)
        self.MissionContainer.SetScrollBar(self.scrollbar)

    def UpdateMissions(self, missionValue, targetVnum, desc):
        desc = desc.replace('#', ' ').title()
        upData = { 'mission_value': int(missionValue), 'target_value': int(targetVnum), 'desc': desc, 'player_val' : 0, 'reward_arr' : [], 'aff_arr' : [] }
        self.missionsList.append(upData)

    def UpdateMissionItemReward(self, idx, vnum, count):
        try:
            itemList = (vnum, count)
            self.missionsList[idx]['reward_arr'].append(itemList)
        except: pass

    def UpdateMissionAffReward(self, idx, affType, affVal):
        try:
            affList = (affType, affVal)
            self.missionsList[idx]['aff_arr'].append(affList)
        except: pass

    def UpdatePlayerValue(self, idx, value):
        try:
            i = int(idx)
            if 0 <= i < len(self.missionsList):
                self.missionsList[i]['player_val'] = int(value)
            items = self.MissionContainer.itemList
            if 0 <= i < len(items):
                items[i].UpdatePlayerValue(value)
                if i == self.selectedIndex:
                    self.LoadMissionInfos()
        except Exception as e:
            pass

    def LoadMissions(self):
        self.MissionContainer.RemoveAllItems()
        for idx, elm in enumerate(self.missionsList):
            info = MissionButtons(self, idx, elm['mission_value'], elm['target_value'], elm['desc'], elm['player_val'], elm['reward_arr'], elm['aff_arr'])
            self.MissionContainer.AppendItem(info)
        self.DisableRefreshSymbol()
        self.SelectFirstItem()

    def SelectFirstItem(self):
        if self.MissionContainer.itemList:
            self.MissionContainer.itemList[0].ButtonAction()

    def EnableRefreshSymbol(self):
        self.RefreshSymbol.Show()

    def DisableRefreshSymbol(self):
        self.RefreshSymbol.Hide()

    def SetUpButtons(self):
        for btn in self.MissionContainer.itemList:
            btn.UpButton()

    def LoadMissionInfos(self):
        info = self.missionsList[self.selectedIndex]
        statText = "Devam ediyor"
        if info['player_val'] >= info['mission_value']:
            statText = "Tamamlandı"
        self.status_text.SetText(statText)

        for lbl in self.affect_text_list:
            lbl.SetText("")

        cls = uiToolTip.ItemToolTip()
        for idx, aff in enumerate(info['aff_arr']):
            if idx >= len(self.affect_text_list):
                break
            affText = cls.ExternGetAffectString(aff[0], aff[1])
            self.affect_text_list[idx].SetText(affText if affText else "")

        targetVnum = info['target_value']
        targetName = nonplayer.GetMonsterName(targetVnum) if targetVnum > 0 else "-"
        self.desc_text_list[0].SetText("Hedef : {}".format(targetName if targetName else str(targetVnum)))
        self.desc_text_list[1].SetText("Açıklama : %s" % info['desc'])
        self.desc_text_list[2].SetText("İlerleme : {} / {}".format(info['player_val'], info['mission_value']))

    def OnRunMouseWheel(self, a):
        if not self.IsInPosition():
            return False
        if not self.scrollbar.IsShow():
            return False
        if a > 0:
            self.scrollbar.OnUp()
        else:
            self.scrollbar.OnDown()
        return True

import wndMgr
class MissionButtons(ui.Window):
    ROOT = "battlepass/"
    WIDTH = 290
    def __init__(self, parent, idx, mission_value, target_value, desc, player_val, item_list, aff_list):
        super(MissionButtons, self).__init__()
        self.SetParent(parent)
        self.parent = parent
        self.idx = int(idx)
        self.mission_value = int(mission_value)
        self.target_value = int(target_value)
        self.desc = str(desc)
        self.player_val = int(player_val)
        self.item_list = item_list
        self.aff_list = aff_list
        self.ToolTipItem = uiToolTip.ItemToolTip()
        # self.SetColor(ui.NewListBoxItem.DEFAULT_COLOR)
        self.SetSize(self.WIDTH + 40, 44)
        self.InitItem()
        self.LoadItemRewards()
        self.UpdatePlayerValue(self.player_val)

    def __del__(self):
        super(MissionButtons, self).__del__()
        del self.parent
        del self.idx
        del self.mission_value
        del self.target_value
        del self.desc
        del self.button
        del self.missionImg
        del self.imgGaugeBack
        del self.imgGauge
        del self.ToolTipItem
        del self.item_list
        del self.aff_list
        del self.player_val

    def InitItem(self):
        self.button = ui.RadioButton()
        self.button.SetParent(self)
        self.button.SetUpVisual(self.ROOT + "mission_bg_normal.tga")
        self.button.SetOverVisual(self.ROOT + "mission_bg_over.tga")
        self.button.SetDownVisual(self.ROOT + "mission_bg_selected.tga")
        self.button.SetEvent(lambda: self.ButtonAction())
        self.button.SetPosition(0, 0)
        self.button.Show()
        # self.RegisterComponent(self.button)

        self.missionText = ui.TextLine()
        self.missionText.SetParent(self.button)
        self.missionText.SetPosition(50, 5)
        self.missionText.SetText(self.desc)
        self.missionText.Show()
        # self.RegisterComponent(self.missionText)

        self.imgGaugeBack = ui.ImageBox()
        self.imgGaugeBack.SetParent(self.button)
        self.imgGaugeBack.LoadImage(self.ROOT + "mission_progress_empty.tga")
        self.imgGaugeBack.SetPosition(50, 25)
        self.imgGaugeBack.Show()
        # self.RegisterComponent(self.imgGaugeBack)

        self.imgGauge = ui.AniImageBox()
        self.imgGauge.SetParent(self.imgGaugeBack)
        self.imgGauge.AppendImage(self.ROOT + "mission_progress_middle.tga")
        self.imgGauge.SetPosition(7, 2)
        self.UpdatePlayerValue()
        # self.imgGauge.SetPercentage(0,100)
        self.imgGauge.Show()
        # self.RegisterComponent(self.imgGauge)

        # self.missionImg = ui.ImageBox()
        # self.missionImg.SetParent(self)
        # self.missionImg.LoadImage(self.ROOT + "mission_1_small.tga")
        # self.missionImg.SetPosition(3, 1)
        # self.missionImg.Show()
        # self.RegisterComponent(self.missionImg)

        self.rewardSlot = ui.GridSlotWindow()
        self.rewardSlot.SetParent(self)
        self.rewardSlot.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
        self.rewardSlot.ArrangeSlot(0, 3, 1, 32, 32, 0, 0)
        self.rewardSlot.SetOverInItemEvent(ui.__mem_func__(self.OnOverInItem))
        self.rewardSlot.SetOverOutItemEvent(ui.__mem_func__(self.OnOverOutItem))
        self.rewardSlot.SetPosition(self.WIDTH - 105, 6)
        self.rewardSlot.Show()
        # self.RegisterComponent(self.rewardSlot)

        self.sendButton = ui.Button()
        self.sendButton.SetParent(self)
        self.sendButton.SetUpVisual(self.ROOT + "target.tga")
        self.sendButton.SetOverVisual(self.ROOT + "target_h.tga")
        self.sendButton.SetDownVisual(self.ROOT + "target_d.tga")
        self.sendButton.SetEvent(lambda: self.EndMission())
        self.sendButton.SetPosition(self.WIDTH + 2, 0)
        self.sendButton.SetToolTipText(localeInfo.GOREV_BITIR)
        self.sendButton.Show()

    def LoadItemRewards(self):
        for idx,elm in enumerate(self.item_list):
            if idx > 2: break
            self.rewardSlot.SetItemSlot(idx, int(elm[0]), int(elm[1]))
        self.rewardSlot.RefreshSlot()

    def UpdatePlayerValue(self, val = 0):
        if val > 0:
            self.player_val = int(val)
        try:
            perc = (float(self.player_val) / float(self.mission_value)) * 100
            perc = min(100, perc)
        except ZeroDivisionError:
            perc = 0
        self.imgGauge.SetPercentage(perc, 100)

    def OnOverInItem(self, slotIndex):
        if self.ToolTipItem:
            vnum = int(self.item_list[slotIndex][0])
            self.ToolTipItem.SetItemToolTip(vnum)

    def OnOverOutItem(self):
        if self.ToolTipItem:
            self.ToolTipItem.HideToolTip()
            self.ToolTipItem.ClearToolTip()

    def EndMission(self):
        net.SendBattlePassEndPacket(int(self.idx))

    def ButtonAction(self):
        self.parent.SetUpButtons()
        self.button.Down()
        self.parent.selectedIndex = self.idx
        self.parent.LoadMissionInfos()

    def UpButton(self):
        self.button.SetUp()

    def Close(self):
        self.OnOverOutItem()
        self.Hide()