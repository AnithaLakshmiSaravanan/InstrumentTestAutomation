"""
This test compares a screenshot of the home screen with a golden image,
using a fixed date and time to ensure consistency.
It also verifies that the DEV CREATE_SCREENDUMP command works correctly.
"""
import datetime
from pathlib import Path
import re
import zlib
from PIL import Image
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS

FIXED_DATETIME = datetime.datetime(2020, 1, 1, 12, 0, 0, 0)
ALSO_LOG_SCREENSHOT = True
GOLDEN_SCREENSHOT_TO_COMPARE = Path(__file__).resolve().parent / "golden_screenshot_home_err067.png"


class TestCompareHomeScreen(BaseTestGeneral):

    def setup(self):
        """ Capture instrument's original time"""
        self.orig_time = self.get_instrument_time()

    def teardown(self):
        """ Restore correct time on instrument """
        self.restore_time()

    def restore_time(self):
        """ Restore the current time on the instrument, so that it doesn't cause issues for other tests. """
        self.logging.info("Back to the future")
        self.set_instrument_time(datetime.datetime.now())
        restored_time = self.get_instrument_time()
        self.logging.info("Original time {}".format(self.orig_time))
        self.logging.info("Time now {}".format(restored_time))

    @staticmethod
    def calculate_png_pixel_crc32(file_path):
        """
        Reads a PNG, converts pixels to little-endian 00RRGGBB words,
        and returns the CRC32 checksum.
        """

        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Golden screenshot not found: {file_path}")

        # Open the image and ensure it's in RGB mode
        with Image.open(file_path) as img:
            img = img.convert('RGB')
            pixels = img.load()
            width, height = img.size

            # Create a byte array to hold the raw pixel data
            # Each pixel is 4 bytes (FF, RR, GG, BB)
            raw_data = bytearray()

            for y in range(height):
                for x in range(width):
                    r, g, b = pixels[x, y]

                    # Format: FFRRGGBB as Little-Endian
                    # This means the bytes are stored: BB, GG, RR, FF
                    raw_data.append(b)  # Least significant
                    raw_data.append(g)
                    raw_data.append(r)
                    raw_data.append(0xff)  # Most significant (FF)

            # Calculate CRC32
            crc = zlib.crc32(raw_data)

            # Ensure result is an unsigned 32-bit integer
            return crc & 0xFFFFFFFF

    def test_compare_home_screen(self):
        """ Because we need to set a fixed date and time to get consistent screenshots,
        we also trigger the invalid date alert, so that is also expected in the comparison.
        This also verifies the function of the DEV CREATE_SCREENDUMP command.

        Run on debug, as it always has battery at 100%.
        """
        self.log_start("Compare home screen with golden image, fixed time, invalid date alert",
                       "Debug")

        self.set_instrument_time(FIXED_DATETIME)
        self.do_login_admin()

        log = self.wait_for_serial_output(OK_STATUS, wrapped_command="DEV CREATE_SCREENDUMP")
        if ALSO_LOG_SCREENSHOT:
            self.screenshot_to_log()

        match = re.search(r'screendumps\S+', log)
        screenshot = match.group(0)
        self.wait_for_serial_output(OK_STATUS, wrapped_command="FILE DIR /")
        crc_log = self.wait_for_serial_output(OK_STATUS, wrapped_command=fr"FILE CRC {screenshot}")
        match = re.search(r'LOG: CRC=([0-9A-Fa-f]+)', crc_log)
        instrument_crc = int(match.group(1), 16)
        self.logging.info(f"Instrument screenshot CRC32: {instrument_crc:08X}")
        golden_crc = self.calculate_png_pixel_crc32(GOLDEN_SCREENSHOT_TO_COMPARE)
        self.logging.info(f"Golden     screenshot CRC32: {golden_crc:08X}")

        assert instrument_crc == golden_crc, "Hashes of screenshots did not match"

        self.log_complete()
