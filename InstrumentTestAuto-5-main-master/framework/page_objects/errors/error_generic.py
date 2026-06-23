'''
Created on 10 Dec 2018

@author: NHO
'''
from framework.config.ui_version import UI_OLD, UI_NEW
from framework.page_objects.ui_object import UIObject

# LumiraDX classic UI OK button locations
ok_button_1line_error = (10, 491), (460, 70)
ok_button_2line_error = (10, 502), (460, 70)
ok_button_3line_error = (10, 518), (460, 70)
ok_button_4line_error = (10, 532), (460, 70)
ok_button_5line_error = (10, 536), (460, 70)
ok_button_7line_error = (10, 549), (460, 70)
ok_button_8line_error = (10, 570), (460, 70)

# Roche rebrand Confirm button locations
confirm_button_1line_error = (326, 497), (132, 48)
confirm_button_2line_error = (326, 511), (132, 48)  # 003 007 008 109
confirm_button_3line_error = (326, 524), (132, 48)  # 002 004 016 108
confirm_button_4line_error = (326, 539), (132, 48)  # 102 115
confirm_button_5line_error = (326, 552), (132, 48)  # 005 119
confirm_button_6line_error = (326, 565), (132, 48)
confirm_button_7line_error = (326, 579), (132, 48)  # assert
confirm_button_8line_error = (326, 592), (132, 48)

dynamic_button_3line_error = UIObject({UI_OLD: ok_button_3line_error, UI_NEW: confirm_button_3line_error})
ok_button_assert = UIObject({UI_OLD: ok_button_7line_error, UI_NEW: confirm_button_5line_error})
