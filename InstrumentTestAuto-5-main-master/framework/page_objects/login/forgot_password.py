"""
Forgotten password modals
"""
from __future__ import absolute_import

from framework.config.ui_version import UI_NEW
from framework.page_objects.errors import confirm_button_2line_error
from framework.page_objects.popups import ok_button_4line_generic
from framework.page_objects.ui_object import UIObject

# (Top left x, top left y), (width, height)

# Forgotten password, no critical access
# 4 line body
# 2 side-by-side buttons
cancel_button_fpwd = UIObject((18, 525), (215, 28.7))
reset_button_fpwd = UIObject((248, 525), (215, 28.7))
cancel_button_fpwd.alt((27, 523), (120, 48), version=UI_NEW)
reset_button_fpwd.alt((346, 523), (106, 48), version=UI_NEW)

# Reset Admin Password code
# one button, 4 lines
ok_button_resetcode = UIObject(ok_button_4line_generic)
ok_button_resetcode.alt(confirm_button_2line_error, version=UI_NEW)

# Forgotten password, critical access
# 8 line body, 3 options, vertical
cancel_button_crit_fpwd = UIObject((18, 472), (438, 70))
reset_button_crit_fpwd = UIObject((18, 542), (438, 70))
critical_button_crit_fpwd = UIObject((18, 609), (438, 70))
cancel_button_crit_fpwd.alt((24, 500), (430, 50), version=UI_NEW)
reset_button_crit_fpwd.alt((24, 560), (430, 50), version=UI_NEW)
critical_button_crit_fpwd.alt((24, 625), (430, 50), version=UI_NEW)

# Invalid/expired reset code
ok_button_expiredcode = UIObject((18, 478), (438, 70))
ok_button_expiredcode.alt((323, 490), (129, 50), version=UI_NEW)
