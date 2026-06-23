"""
Change password settings and workflow
"""

from __future__ import absolute_import

from framework.config.ui_version import UI_NEW
from framework.page_objects.shared_objects.shared_page_objects import back_button, done_button
from framework.page_objects.ui_object import UIObject

# (Top left x, top left y), (width, height)
# Change Password 3 screen (first screen after reset code)
change_password_new_password_field_nokbd = UIObject((20, 254), (440, 45))
change_password_new_password_field_nokbd.alt((20, 220), (300, 45), version=UI_NEW)
change_password_confirm_password_field_nokbd = (20, 347), (440, 45)

# Change Password 3 screen, with keyboard
change_password_new_password_field_kbd = (20, 152), (440, 45)
change_password_confirm_password_field_kbd = UIObject((20, 249), (440, 45))
change_password_confirm_password_field_kbd.alt((20, 295), (350, 23), version="2.0")
change_password_confirm_password_field_kbd.alt((20, 243), (350, 50), version=UI_NEW)

# Cancel dialog
discard_changes_cancel_button = UIObject((10, 468), (226, 65))
discard_changes_confirm_button = UIObject((242, 468), (226, 65))
discard_changes_cancel_button.alt((25, 480), (120, 50), version=UI_NEW)
discard_changes_confirm_button.alt((325, 480), (130, 50), version=UI_NEW)

# Confirm change dialog
change_password_cancel_button = (10, 468), (226, 65)
change_password_proceed_button = (242, 468), (226, 65)

# Change password select admin or general user
change_password_admin_button = (10, 115), (460, 70)
change_password_general_user_button = (10, 185), (460, 70)

# Enter admin pwd to make changes
change_password_admin_password_field = (20, 245), (300, 45)

# Invalid admin pwd confirmation, 1 line with OK
ok_button_invalid_creds = UIObject((18, 465), (438, 70))
ok_button_invalid_creds.alt((322, 465), (130, 50), version=UI_NEW)

# Confirmation incorrect, 2 lines with OK
ok_button_confirmation_incorrect = UIObject((18, 478), (438, 70))
ok_button_confirmation_incorrect.alt(324, 480, 130, 48, version=UI_NEW)

# Invalid password (collision), 3 lines with OK (estimate)
ok_button_invalid_password = UIObject((18, 490), (438, 70))
ok_button_invalid_password.alt(324, 480, 130, 48, version=UI_NEW)


cancel_button = back_button
next_button = done_button
done_button
