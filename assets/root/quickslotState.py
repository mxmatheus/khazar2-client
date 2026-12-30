import os
import app
import player

FILE_NAME = 'config/quickslot_%d.cfg'
_characterID = 0
_page = 0


def Activate(characterID):
	global _characterID, _page
	_characterID = max(0, int(characterID))
	player.SetQuickSlotExpanded(0)
	_page = 0
	if not _characterID:
		return
	try:
		with open(FILE_NAME % _characterID, 'r', encoding='utf-8') as f:
			parts = f.read(32).split()
		if len(parts) in (1, 2):
			page = int(parts[-1])
			if 0 <= page < 4:
				_page = page
	except (OSError, ValueError):
		pass


def IsExpanded():
	return player.IsQuickSlotExpanded()


def GetPage():
	return _page


def _Save():
	if not _characterID:
		return False
	try:
		path = FILE_NAME % _characterID
		tmp_path = path + '.tmp'
		os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
		with open(tmp_path, 'w', encoding='utf-8') as f:
			f.write('%d\n' % _page)
		os.replace(tmp_path, path)
		return True
	except OSError:
		return False


def SetExpanded(expanded):
	expanded = bool(expanded)
	if IsExpanded() != expanded:
		player.SetQuickSlotExpanded(expanded)


def SetPage(page):
	global _page
	if 0 <= page < 4 and _page != page:
		_page = page
		_Save()
