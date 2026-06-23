"""
Admin connect user settings menu
"""
from __future__ import absolute_import
from framework.page_objects.shared_objects.shared_page_objects import home_button

# position (x, y) size (w, h)
# List of options
connect_display_admin = (453, 141), (12, 17)
connect_sounds_admin = (453, 211), (12, 17)
connect_date_time_admin = (453, 301), (12, 17)
connect_automatic_power_off_admin = (453, 371), (12, 17)
connect_test_management_admin = (453, 464), (12, 17)
connect_access_control_admin = (453, 550), (12, 17)
connect_factory_reset_admin = (5, 775), (470, 70)

# About & Legal also displayed but not used in any test
home_button

# Factory Reset modals in 'popups' folder
