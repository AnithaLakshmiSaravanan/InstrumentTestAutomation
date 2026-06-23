"""
Calculate percentages of key value named items.

 * Read in a csv product output file of the processMapFile.py.
 * It contains a formatted CSV file with key values at the top.
 * Read each value, calculate its percentage used against a fixed values.

Example usage:

    python calckeyvalues.py -f map_vals.csv -a 0.75 -r 0.9

"""

from __future__ import absolute_import
from __future__ import print_function
import argparse
import csv
import sys
import os

# <editor-fold desc="Globals">

# A0
# This corresponds to BOOTLOADER_size in stm32f779xx_flash.icf.
# NOTE: The bootloader repo (freya) is separate from the the main application repo (freya) so only the
# startup_fake_bootloader is being checked here.
BOOTLOADER_SIZE = 0x20000
# NOTE: We do not track A1 (VersionInfo), A2 (.intvec), A3 (POST_DATA) A4 (.checksum) since the regions are fixed.

# P2 is the ROM region defined via __ICFEDIT_region_ROM_end__ and __ICFEDIT_region_ROM_start__ in stm32f779xx_flash.icf.
# It is the essentially .text and .rodata sections.
ROM_SIZE = 0x081FFFFF - 0x08020000

# P4
# This corresponds to CSTACK_RAM_size == __ICFEDIT_size_cstack__ in stm32f779xx_flash.icf.
CSTACK_SIZE = 0x400

# This incorporates both P5 (CRYPTO_RAM) and P6 (DMA_RAM).
# This corresponds to DMA_RAM_size in stm32f779xx_flash.icf.
DMA_RAM_SIZE = 2*0x4000

# P3 is the ROM region defined via MAIN_APP_RAM_end and MAIN_APP_RAM_start in stm32f779xx_flash.icf.
# It is the essentially .data and .bss section.
RAM_SIZE = 0x80000 - 0x400 - DMA_RAM_SIZE - CSTACK_SIZE

# P7 is exclusively for gx_display_driver_24xrgb.
# This corresponds to FRAME_BUFFER_size in stm32f779xx_flash.icf.
FB_RAM_SIZE = 0x190500

# P10 is SD_RAM_BANK2 and has the following size.
# This corresponds to SDRAM_DEVICE_size in stm32f779xx_flash.icf.
SDRAM_DEVICE_SIZE = 0x01000000

# This incorporates both P8 and P9 (GUI_DATA in SD_RAM_BANK1)
# This corresponds to GUI_DATA_end and GUI_DATA_start in stm32f779xx_flash.icf.
GUI_DATA_SIZE = SDRAM_DEVICE_SIZE - FB_RAM_SIZE

# This corresponds to NOR_FLASH_DEVICE_size in stm32f779xx_flash.icf.
# NOTE: EXT_NOR_BLOCK is not being tracked here.
NOR_FLASH_DEVICE_SIZE = 0x02000000

preferred_order = ["bootloader",
                   "ROM",
                   "CSTACK",
                   "DMA_RAM_total",
                   "RAM",
                   "FB_RAM",
                   "SD_RAM_BANK2",
                   "GUI_DATA",
                   r"Drv.*",
                   r"ymodem.*",
                   r"audioPrompt.*",
                   "whole_RAM",
                   "whole_ROM",
                   "whole_SDRAMBANK_1",
                   "whole_SDRAMBANK_2",
                   "whole_NORFLASH"
                   ]

# Those commented out here are always at the maximum.
max_sizes = {
             # "bootloader": BOOTLOADER_SIZE,
             # "ROM": ROM_SIZE,
             # "CSTACK": CSTACK_SIZE,
             # "DMA_RAM_total": DMA_RAM_SIZE,
             # "RAM": RAM_SIZE,
             # "FB_RAM": FB_RAM_SIZE,
             # "SD_RAM_BANK2": SDRAM_DEVICE_SIZE,
             # "GUI_DATA": GUI_DATA_SIZE,
             "whole_RAM": 0x00080000,
             "whole_ROM": BOOTLOADER_SIZE + ROM_SIZE,
             "whole_SDRAMBANK_1": 0x01000000,
             "whole_SDRAMBANK_2": 0x01000000,
             "whole_NORFLASH": 0x02000000
}

# </editor-fold>


parser = argparse.ArgumentParser()
parser.add_argument('-f', '--filename',
                    help='The input data file; a filename prefix is sufficient here', required=True)
parser.add_argument('-a', '--amberlevel',
                    help='The percentage (e.g. 0.2 is 20%) for the red warning level', required=True)
parser.add_argument('-r', '--redlevel',
                    help='The percentage (e.g. 0.2 is 20%) for the red warning level', required=True)
args = vars(parser.parse_args())

FILE_NAME = args['filename']
AMBER_LEVEL = float(args['amberlevel'])
RED_LEVEL = float(args['redlevel'])

assert AMBER_LEVEL <= 1.0 and RED_LEVEL <= 1.0, "Levels must be less than 100%"
assert AMBER_LEVEL <= RED_LEVEL, "Amber level must be less than red level"

with open(FILE_NAME, "rb") as f:
    reader = csv.DictReader(f)
    for row in reader:
        # Break after the first row as we're only interested in that one.
        break

    has_exceeded_amber_tide_mark = False
    has_exceeded_red_tide_mark = False
    print("[section] [used] [available] [comment]")

    for m in [p for p in preferred_order if "whole_" in p]:

        error_msg = ""
        percent = int((float(row[m]) / float(max_sizes[m])) * 100)

        amount_left = ((max_sizes[m] - int(row[m])) / 1024) / 1024

        if int(row[m]) > max_sizes[m]:
            error_msg = "Error: exceeds maximum ({}%) {} MB free".format(percent, amount_left)
            has_exceeded_amber_tide_mark = True
            has_exceeded_red_tide_mark = True
        elif percent > RED_LEVEL * 100:
            error_msg = "Red warning ({}%) {} MB free".format(percent, amount_left)
            has_exceeded_red_tide_mark = True
        elif percent > AMBER_LEVEL * 100:
            error_msg = "Amber warning ({}%) {} MB free".format(percent, amount_left)
            has_exceeded_amber_tide_mark = True
        else:
            error_msg = "({}%) {} MB free".format(percent, amount_left)

        print(m, row[m], max_sizes[m], error_msg)

    if has_exceeded_red_tide_mark:
        print("At least one section has exceeded its red limits.")
        exit(2)

    if has_exceeded_red_tide_mark:
        print("At least one section has exceeded its amber limits.")
        exit(1)
