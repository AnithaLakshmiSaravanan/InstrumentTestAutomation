
import os

def generate_lct_file(header_bin, content_bin):
    lct_file = content_bin.replace(".bin", ".lct")
    with open(lct_file, 'wb') as outfile:
        with open(header_bin, 'rb') as hfile:
            outfile.write(hfile.read())
        with open(content_bin, 'rb') as cfile:
            outfile.write(cfile.read())


def process_files(head_bin_file, content_folder):
    # List all .bin files in the specified folder
    content_files = [f for f in os.listdir(content_folder) if f.endswith('.bin')]

    for content_file in content_files:
        if content_file.endswith('_file0.bin'):
            continue
        else:
            # Get the full path to the content file
            content_bin_file = os.path.join(content_folder, content_file)

            own_header = content_bin_file.replace('.bin', '_file0.bin')
            if os.path.exists(own_header):
                this_header = own_header
            else:
                this_header = head_bin_file
            # Generate the .lct file using the header file and current content file
            generate_lct_file(head_bin_file, content_bin_file)
            print(f"Generated LCT file for: {content_bin_file}")


# Specify the header file path
head_bin_file = 'tag_files/tag_binaries/ddimer_binaries/Master_DDimer_1000243_file0.bin'
#head_bin_file = 'tag_files/tag_binaries/ddimer_binaries/DDimer_1000743_uom_v2_all_units_displayed_file0.bin'

# Specify the folder containing the content files
content_folder = 'tag_files/tag_binaries/ddimer_binaries'

# Process the files to generate LCT files
process_files(head_bin_file, content_folder)
