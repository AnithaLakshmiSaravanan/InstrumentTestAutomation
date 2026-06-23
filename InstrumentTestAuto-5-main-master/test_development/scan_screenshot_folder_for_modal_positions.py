"""
Experimental script to search a set of screenshots for the max/min positions of modal features, so we can know
where to start and end scans for those features in the framework.
Point it at a folder with an unzipped set of screenshots.
"""

import os
import sys
import glob
from PIL import Image

# --- Configuration Constants ---

# Column X-coordinates to scan
RIGHT_COLUMN_X = 454
LEFT_COLUMN_X = 25

# Colors to detect (as RGB tuples)
MODAL_BUTTON_BORDER_COLOUR = (0xDD, 0xD9, 0xD5)  # (221, 217, 213)
YELLOW_BANNER_COLOR = (0xFF, 0xC4, 0x14)  # (255, 196, 20)
RED_BANNER_COLOR = (0xCC, 0x00, 0x33)  # (204, 0, 51)
MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR = (0xC2, 0xBA, 0xB5)  # (194, 186, 181)

def analyze_column(pixel_column):
    """
    Analyzes a single vertical pixel column for feature colors.

    Returns:
        dict: A dictionary with analysis results:
              {
                  'border_range': (start_y, end_y),
                  'yellow_min_max': (min_y, max_y),
                  'red_min_max': (min_y, max_y)
              }
    """

    # Border state
    border_start = None
    border_end = None
    in_border = False
    found_horizontal_line = False

    # Banner Min/Max state
    yellow_min = float('inf')
    yellow_max = float('-inf')
    red_min = float('inf')
    red_max = float('-inf')

    column_height = len(pixel_column)

    for y, pixel in enumerate(pixel_column):

        # --- First, check for the horizontal line trigger ---
        if not found_horizontal_line and pixel == MODAL_BUTTON_AREA_HORIZONTAL_LINE_COLOUR:
            found_horizontal_line = True

        # --- Gated Border Detection Logic ---
        if found_horizontal_line:
            if pixel == MODAL_BUTTON_BORDER_COLOUR:
                if not in_border and border_start is None:
                    border_start = y
                    in_border = True
            elif in_border:
                border_end = y - 1
                in_border = False

        # --- Banner Detection Logic (un-gated) ---
        if pixel == YELLOW_BANNER_COLOR:
            yellow_min = min(yellow_min, y)
            yellow_max = max(yellow_max, y)

        if pixel == RED_BANNER_COLOR:
            red_min = min(red_min, y)
            red_max = max(red_max, y)

    # After-loop check for border
    if in_border:
        border_end = column_height - 1

    # Format banner results
    yellow_min_max = (yellow_min, yellow_max) if yellow_min != float('inf') else (None, None)
    red_min_max = (red_min, red_max) if red_min != float('inf') else (None, None)

    return {
        'border_range': (border_start, border_end),
        'yellow_min_max': yellow_min_max,
        'red_min_max': red_min_max
    }


def process_images_in_directory(directory_path):
    """
    Scans all PNGs in a directory and reports on pixel features.
    Reports min/max border locations ONLY for files that also have a banner.
    Also reports min/max Y for banners across all files.
    """
    if not os.path.isdir(directory_path):
        print(f"Error: Directory not found at '{directory_path}'")
        return

    search_path = os.path.join(directory_path, '*.png')
    png_files = glob.glob(search_path)

    if not png_files:
        print(f"No .png files found in '{directory_path}'")
        return

    print(f"Scanning {len(png_files)} PNG files...\n")

    # --- Statistics tracking ---
    stats = {
        # Button border stats (only for banner files)
        'border_min_start': (float('inf'), None),
        'border_max_start': (float('-inf'), None),
        'border_min_end': (float('inf'), None),
        'border_max_end': (float('-inf'), None),
        # Yellow banner stats (for all files)
        'yellow_min_y': (float('inf'), None),
        'yellow_max_y': (float('-inf'), None),
        # Red banner stats (for all files)
        'red_min_y': (float('inf'), None),
        'red_max_y': (float('-inf'), None)
    }

    for filepath in png_files:
        try:
            with Image.open(filepath) as img:
                pixels = img.load()
                width, height = img.size
                basename = os.path.basename(filepath)

                if width <= RIGHT_COLUMN_X or width <= LEFT_COLUMN_X:
                    print(f"--- SKIPPING: {basename} (Image is too narrow) ---")
                    continue

                print(f"--- Analyzing: {basename} ---")

                # --- Extract and analyze columns ---
                col_right_pixels = [pixels[RIGHT_COLUMN_X, y][:3] for y in range(height)]
                col_left_pixels = [pixels[LEFT_COLUMN_X, y][:3] for y in range(height)]

                results_right = analyze_column(col_right_pixels)
                results_left = analyze_column(col_left_pixels)

                # --- Check for banners in this file ---
                file_has_yellow = results_right['yellow_min_max'][0] is not None or \
                                  results_left['yellow_min_max'][0] is not None
                file_has_red = results_right['red_min_max'][0] is not None or \
                               results_left['red_min_max'][0] is not None
                banner_found_in_file = file_has_yellow or file_has_red

                # --- Report individual file results ---
                print(f"  Column {RIGHT_COLUMN_X}:")
                print(f"    Border Found: y={results_right['border_range'][0]} to y={results_right['border_range'][1]}")
                print(f"    Found Yellow Banner: {results_right['yellow_min_max'][0] is not None}")
                print(f"    Found Red Banner:    {results_right['red_min_max'][0] is not None}")

                print(f"  Column {LEFT_COLUMN_X}:")
                print(f"    Border Found: y={results_left['border_range'][0]} to y={results_left['border_range'][1]}")
                print(f"    Found Yellow Banner: {results_left['yellow_min_max'][0] is not None}")
                print(f"    Found Red Banner:    {results_left['red_min_max'][0] is not None}")
                print("")

                # --- Update global banner statistics (all files) ---
                if file_has_yellow:
                    # Find the min/max yellow Y *for this file*
                    file_yellow_min = min(results_right['yellow_min_max'][0] or float('inf'),
                                          results_left['yellow_min_max'][0] or float('inf'))
                    file_yellow_max = max(results_right['yellow_min_max'][1] or float('-inf'),
                                          results_left['yellow_min_max'][1] or float('-inf'))

                    if file_yellow_min < stats['yellow_min_y'][0]:
                        stats['yellow_min_y'] = (file_yellow_min, basename)
                    if file_yellow_max > stats['yellow_max_y'][0]:
                        stats['yellow_max_y'] = (file_yellow_max, basename)

                if file_has_red:
                    # Find the min/max red Y *for this file*
                    file_red_min = min(results_right['red_min_max'][0] or float('inf'),
                                       results_left['red_min_max'][0] or float('inf'))
                    file_red_max = max(results_right['red_min_max'][1] or float('-inf'),
                                       results_left['red_min_max'][1] or float('-inf'))

                    if file_red_min < stats['red_min_y'][0]:
                        stats['red_min_y'] = (file_red_min, basename)
                    if file_red_max > stats['red_max_y'][0]:
                        stats['red_max_y'] = (file_red_max, basename)

                # --- Update border statistics (ONLY if banner was found) ---
                if banner_found_in_file:
                    for start_y, end_y in [results_right['border_range'], results_left['border_range']]:
                        if start_y is not None:
                            if start_y < stats['border_min_start'][0]:
                                stats['border_min_start'] = (start_y, basename)
                            if start_y > stats['border_max_start'][0]:
                                stats['border_max_start'] = (start_y, basename)
                        if end_y is not None:
                            if end_y < stats['border_min_end'][0]:
                                stats['border_min_end'] = (end_y, basename)
                            if end_y > stats['border_max_end'][0]:
                                stats['border_max_end'] = (end_y, basename)

        except Exception as e:
            print(f"Error processing file {filepath}: {e}")

    # --- Print Summary Statistics ---
    print("=" * 50)
    print("📊 Overall Statistics")
    print("=" * 50)

    # Helper function to format stats for printing
    def format_stat(stat_tuple, not_found_msg="N/A"):
        value, filename = stat_tuple
        if filename is None:
            return not_found_msg
        return f"y={value} (in file: {filename})"

    print("\n--- Banner Statistics (All Files) ---")
    print(f"  Min Yellow Y: {format_stat(stats['yellow_min_y'], 'N/A (Yellow not found)')}")
    print(f"  Max Yellow Y: {format_stat(stats['yellow_max_y'], 'N/A (Yellow not found)')}")
    print(f"  Min Red Y:    {format_stat(stats['red_min_y'], 'N/A (Red not found)')}")
    print(f"  Max Red Y:    {format_stat(stats['red_max_y'], 'N/A (Red not found)')}")

    print("\n--- Border Statistics (Only Banner Files) ---")
    border_not_found_msg = "N/A (Border not found in any banner files)"
    print(f"  Earliest Start: {format_stat(stats['border_min_start'], border_not_found_msg)}")
    print(f"  Latest Start:   {format_stat(stats['border_max_start'], border_not_found_msg)}")
    print(f"  Earliest End:   {format_stat(stats['border_min_end'], border_not_found_msg)}")
    print(f"  Latest End:     {format_stat(stats['border_max_end'], border_not_found_msg)}")


# --- Main execution ---
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scan_screenshot_folder_for_modal_positions.py <path_to_directory>")
        sys.exit(1)

    directory_to_scan = sys.argv[1]
    process_images_in_directory(directory_to_scan)
