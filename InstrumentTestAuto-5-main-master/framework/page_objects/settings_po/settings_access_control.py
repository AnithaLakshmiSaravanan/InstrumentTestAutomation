"""
Change access control settings
"""

from __future__ import absolute_import
from framework.page_objects.shared_objects.shared_page_objects import back_button, done_button

# (Top left x, top left y), (width, height)
# Menu toggles
access_control_builtin_critical_access_toggle = (400, 102), (75, 66)
access_control_builtin_auto_login_toggle = (400, 275), (75, 66)

# Confirmation modal buttons
access_control_builtin_confirm_button = (240, 506), (230, 70)
access_control_builtin_cancel_button = (10, 506), (230, 70)

# Menu toggles - Connect operators
access_control_connect_user_quick_access_toggle = access_control_builtin_critical_access_toggle
access_control_connect_admin_quick_access_toggle = access_control_builtin_auto_login_toggle

# Confirmation modal buttons - Connect operators
access_control_connect_confirm_button = access_control_builtin_confirm_button
access_control_connect_cancel_button = access_control_builtin_cancel_button

cancel_button = back_button
done_button
