# -*- coding: utf-8 -*-
"""
Created on 3 Jan 2018

@author: jgf

"""
from __future__ import absolute_import
from __future__ import print_function
from framework.application.touch_ui import get_touch_center_command



space = (105, 786), (210, 57)
shift = (12, 785), (82, 57)
# digi is button to switch keyboard to digits, shown onscreen as 123!
digi = (199, 716), (82, 58)
# alpha is button to switch keyboard to alphabetical, shown onscreen as abc
alpha = (199, 716), (82, 58)
# euro is button to switch keyboard to accented characters, shown onscreen as some accented chars
euro = (106, 716), (82, 58)
katakana = euro

login = (326, 785), (142, 57)
hide_button = (419, 324), (46, 27)
enter_button = (326, 800), (142, 28)
kb_next_field_button = (55, 330), (27, 17)
kb_prev_field_button = (15, 330), (27, 16)
kb_up_arrow_button = kb_prev_field_button
kb_down_arrow_button = kb_next_field_button

key_maps = {
    "latin_kb_lower": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o',
                       'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '.'],
    "latin_kb_upper": ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O',
                       'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z'],
    "numeric_kb": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", ",", "?", "!", "'", "/",
                   "+", "-", "=", "%", "#", "(", ")", "~", "<", ">", "@"],
    "euro_kb_lower": [u'à', u'á', u'â', u'ä', u'æ', u'å', u'ç', u'è', u'é', u'ë', u'ê', u'î', u'ï', u'ì', u'í',
                      u'ñ', u'ô', u'ö', u'ò', u'ó', u'œ', u'ø', u'ß', u'ù', u'ú', u'ü'],
    "euro_kb_upper": [u'À', u'Á', u'Â', u'Ä', u'Æ', u'Å', u'Ç', u'È', u'É', u'Ë', u'Ê', u'Î', u'Ï', u'Ì', u'Í',
                      u'Ñ', u'Ô', u'Ö', u'Ò', u'Ó', u'Œ', u'Ø', u'ẞ', u'Ù', u'Ú', u'Ü'],
}

kb_map = [[13, 106, 199, 292, 385], [371, 440, 509, 578, 647, 716], (82, 58)]


def __build_kb(src, exts, km):
    """
    Build a keyboard object from the supplied options.
    The characters are listed in the order they appear on the keyboard
    reading from the top left corner, row by row, from left to right.
    @param src: list of characters
    @param exts: extension characters
    @param km: keyboard map co-ordinates
    @return: keyboard object
    """
    len_src = len(src)
    len_ext = len(exts)
    len_row = len(km[0])

    new_kb = []
    for i in range(0, len_src, len_row):
        new_kb.append(src[i:i + len_row])

    if len(new_kb[-1]) + len_ext < len_row:
        new_kb[-1].extend(exts)

    return tuple(new_kb)


kb = __build_kb(key_maps["latin_kb_lower"], ('digit', 'del'), kb_map)
digit_kb = __build_kb(key_maps["numeric_kb"], ('euro', 'alpha', 'del'), kb_map)
euro_kb = __build_kb(key_maps["euro_kb_lower"], ('digit', 'alpha', 'del'), kb_map)


def __get_keyboard_details(char):
    ret_val = [None, None, False, '']

    map_to_kb = {
        "latin_kb_lower": ("latin_kb_lower", kb, False),
        "latin_kb_upper": ("latin_kb_lower", kb, True),
        "numeric_kb": ("numeric_kb", digit_kb, False),
        "euro_kb_lower": ("euro_kb_lower", euro_kb, False),
        "euro_kb_upper": ("euro_kb_lower", euro_kb, True),
    }

    for name, items in key_maps.items():
        if char in items:
            ret_val = [e for e in map_to_kb[name]]
            if ret_val[2]:  # uppercase
                ret_val.append(key_maps[ret_val[0]][items.index(char)])
            else:
                ret_val.append(char)

    return ret_val


def __traverse_kb(from_kb, to_kb):
    """
        Based on the intention to remain on the current keyboard until required to change
        due to the character, this function will determine the transitions needed to move
        from one keyboard to another
    @param from_kb: starting keyboard
    @param to_kb: destination keyboard
    @return: The return value is a tuple with 2 list entries:
            - first, the keys to touch
            - second, the key names
    """
    transitions = {
        "latin_kb_lower": {
            "numeric_kb": ([digi],
                           ['digi']),
            "euro_kb_lower": ([digi, euro],
                              ['digi', 'euro'])
        },

        "numeric_kb": {
            "latin_kb_lower": ([digi],
                               ['digi']),
            "euro_kb_lower": ([euro],
                              ['euro'])
        },

        "euro_kb_lower": {
            "latin_kb_lower": ([alpha],
                               ['alpha']),
            "numeric_kb": ([euro],
                           ['euro'])
        },
    }

    if from_kb != to_kb:
        return transitions[from_kb][to_kb]

    return ([], [])


def _get_object(use_map, use_kb, item):
    x = False
    y = False
    for col, row in enumerate(use_kb):
        try:
            ind = row.index(item)
            x = use_map[0][ind]
            y = use_map[1][col]
        except ValueError:
            pass

        if x and y:
            break

    co_ords = ((x, y), use_map[2])
    return co_ords


def collate_touch_commands(test_text, start_upper=True):
    """Assumes:
        - if start_upper is True, the keyboard starts on alpha upper
        - if start_upper is False, the keyboard starts on alpha lower
        - shift is only effective for one char uppercase.

    Assumes every keyboard is persistent until digi, alpha or euro is clicked.

    returns a list of:
        - keys pressed to enter the given text
        - commands to enter the given text into data fields
    """
    cmds = []
    keys = []

    curr_key_id = 'latin_kb_lower'

    for position, char in enumerate(test_text):

        use_id, use_kb, is_upper, use_char = __get_keyboard_details(char)

        if use_id is not None:
            objs, names = __traverse_kb(curr_key_id, use_id)

            for k, n in zip(objs, names):
                cmds.append(get_touch_center_command(k))
                keys.append(n)

            if is_upper:
                if (position == 0) and start_upper:
                    pass
                else:
                    cmds.append(get_touch_center_command(shift))
                    keys.append('Shift')
            else:
                if (position == 0) and start_upper:
                    cmds.append(get_touch_center_command(shift))
                    keys.append('Shift')
                else:
                    pass

            co_ords = _get_object(kb_map, use_kb, use_char)
            cmds.append(get_touch_center_command(co_ords))
            keys.append(char)
            curr_key_id = use_id

        elif char == ' ':
            cmds.append(get_touch_center_command(space))
            keys.append('Space')

        else:
            print(char)

    return keys, cmds
