#!/usr/bin/env python

"""
Reads pixel data and metadata from a specified file to generate multiple PNG images.
Each block between 'START SCREENSHOT' and 'END SCREENSHOT' results in a new file.
"""

from PIL import Image
import sys
import re
import os
from framework.test.screenshot_delimiters import START_SCREENSHOT, END_SCREENSHOT

# Base name for the output files
OUTPUT_PREFIX = 'katakana/screenshot'


def hex_to_rgb(hex_code):
    """Converts a 6-digit hex string (without '##') to an (R, G, B) tuple."""
    try:
        r = int(hex_code[0:2], 16)
        g = int(hex_code[2:4], 16)
        b = int(hex_code[4:6], 16)
        return r, g, b
    except ValueError:
        return 0, 0, 0


def save_image(rows, max_w, count, fname=None):
    """Helper function to create and save the PNG file."""
    if not rows or max_w == 0:
        print(f"Warning: No data for screenshot {count}, skipping.", file=sys.stderr)
        return

    height = len(rows)
    if fname:
        filename = f"{fname}.png"
    else:
        filename = f"{OUTPUT_PREFIX}_{count}.png"

    try:
        print(f"Creating {max_w}x{height} image: {filename}...", file=sys.stderr)
        img = Image.new('RGB', (max_w, height), (0, 0, 0))
        img_pixels = img.load()

        for y, row_data in enumerate(rows):
            for x, pixel in enumerate(row_data):
                img_pixels[x, y] = pixel

        img.save(filename)
        print(f"Success! Saved '{filename}'", file=sys.stderr)
    except Exception as e:
        print(f"Error saving {filename}: {e}", file=sys.stderr)


def main():
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <your_input_log_file>", file=sys.stderr)
        sys.exit(1)

    input_filename = sys.argv[1]
    if not os.path.exists(input_filename):
        print(f"Error: File not found at '{input_filename}'", file=sys.stderr)
        sys.exit(1)

    # --- Initialize State ---
    screenshot_count = 1
    output_image_rows = []
    pixel_buffer = []
    current_row_width = 0
    max_width = 0
    parsing_screenshot = False

    width_regex = re.compile(r"DEV READ_FRAMEBUFFER: Width is (\d+)")
    pixel_regex = re.compile(r"##([ 0-9a-fA-F]{6})")

    print(f"Reading from file: '{input_filename}'", file=sys.stderr)

    try:
        with open(input_filename, 'r', encoding='utf-8') as f:
            for line in f:
                # 1. Detect START
                if START_SCREENSHOT in line:
                    parsing_screenshot = True
                    output_image_rows = []
                    pixel_buffer = []
                    current_row_width = 0
                    max_width = 0
                    print(f"\n--- Processing Screenshot {screenshot_count} ---", file=sys.stderr)
                    continue

                # 2. Detect END
                if END_SCREENSHOT in line and parsing_screenshot:
                    # Finalize the last row if buffer has data
                    if current_row_width > 0 and pixel_buffer:
                        row_data = pixel_buffer[:current_row_width]
                        output_image_rows.append(row_data)

                    # Save this specific screenshot
                    fname_match = re.search(fr"{END_SCREENSHOT} (\S+)", line)
                    if fname_match:
                        fname = fname_match.group(1)
                    else:
                        fname = None
                    save_image(output_image_rows, max_width, screenshot_count, fname=fname)

                    # Increment and Reset
                    screenshot_count += 1
                    parsing_screenshot = False
                    continue

                # 3. Process data while inside a block
                if parsing_screenshot:
                    width_match = width_regex.search(line)
                    if width_match:
                        # Process previous row if logic dictates
                        if current_row_width > 0 and pixel_buffer:
                            row_data = pixel_buffer[:current_row_width]
                            output_image_rows.append(row_data)
                            pixel_buffer = pixel_buffer[current_row_width:]

                        current_row_width = int(width_match.group(1))
                        max_width = max(max_width, current_row_width)

                    found_pixels = pixel_regex.findall(line)
                    if found_pixels:
                        pixel_buffer.extend([hex_to_rgb(p) for p in found_pixels])

                    # While there is enough data to complete a row in the buffer, append it to the rows list
                    while 0 < current_row_width <= len(pixel_buffer):
                        row_data = pixel_buffer[:current_row_width]
                        output_image_rows.append(row_data)
                        pixel_buffer = pixel_buffer[current_row_width:]
            save_image(output_image_rows, max_width, screenshot_count, fname=None)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if screenshot_count == 1 and not parsing_screenshot:
        print("No screenshots found in log.", file=sys.stderr)


if __name__ == "__main__":
    main()
