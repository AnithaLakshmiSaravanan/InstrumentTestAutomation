"""
Set up class variables and names for the different UI versions. For now just "old" and "new" but
we can refactor these as needed in future

UIVersion.ui_version is assigned during each startup withing test.py software_to_version_data method
"""

UI_NEW = "new"
UI_OLD = "old"

class UIVersion():
    UI_NEW = UI_NEW
    UI_OLD = UI_OLD
    ui_version = None
