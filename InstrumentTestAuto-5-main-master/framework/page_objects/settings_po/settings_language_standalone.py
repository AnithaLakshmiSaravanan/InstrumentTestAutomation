from __future__ import absolute_import

from framework.config.ui_version import UI_NEW
from framework.page_objects.shared_objects.shared_page_objects import back_button,\
    done_button
from framework.page_objects.ui_object import UIObject

dansk_tick = UIObject((432, 141), (18, 18))
deutsch_tick = UIObject((432, 204), (18, 18))
english_tick = UIObject((432, 281), (18, 18))
espanol_tick = UIObject((432, 351), (18, 18))
francais_tick = UIObject((432, 421), (18, 18))
italiano_tick = UIObject((432, 491), (18, 18))
nederlands_tick = UIObject((432, 561), (18, 18))
norsk_tick = UIObject((432, 631), (18, 18))
brasil_tick = UIObject((432, 701), (18, 18))
portugal_tick = UIObject((432, 771), (18, 18))
suomi_tick = UIObject((432, 841), (18, 18))

# Old values actually seem to work on new, too.
dansk_tick.alt(     (428, 119), (21, 21), version=UI_NEW)
deutsch_tick.alt(   (428, 189), (21, 21), version=UI_NEW)
english_tick.alt(   (428, 259), (21, 21), version=UI_NEW)
espanol_tick.alt(   (428, 329), (21, 21), version=UI_NEW)
francais_tick.alt(  (428, 399), (21, 21), version=UI_NEW)
italiano_tick.alt(  (428, 469), (21, 21), version=UI_NEW)
nederlands_tick.alt((428, 539), (21, 21), version=UI_NEW)
norsk_tick.alt(     (428, 609), (21, 21), version=UI_NEW)
brasil_tick.alt(    (428, 679), (21, 21), version=UI_NEW)
portugal_tick.alt(  (428, 749), (21, 21), version=UI_NEW)
suomi_tick.alt(     (428, 819), (21, 21), version=UI_NEW)


back_button
done_button
