
from __future__ import print_function
INFILE_DEFAULT_PATH = r'8256_9536_pociFirmware.hex'
OUTFILE_DEFAULT_PATH = 'firmware_int.hex'
EXTERNAL_ADDRESS_START = ':0200000460009A'
TERMINATOR = ':00000001FF'

# Note these are dependant on OS
EXTERNAL_ADDRESS_START_LINE_LENGTH = 17
TERMINATOR_LINE_LENGTH = 13

# :TODO:: This is a quick dirty script and can be improved to be less brittle
# File pathing etc should be on command line


def make_internal_hex(infile_path=INFILE_DEFAULT_PATH, outfile_path=OUTFILE_DEFAULT_PATH):

    write_line = True
    prev_line = ''
    with open(infile_path, 'r') as infile:
        with open(outfile_path, 'w+') as outfile:
            for line in infile:
                if EXTERNAL_ADDRESS_START in line and len(line) == EXTERNAL_ADDRESS_START_LINE_LENGTH:
                    print('Found start of external memory')
                    write_line = False

                if TERMINATOR in line and len(line) == TERMINATOR_LINE_LENGTH:
                    print('found terminator')
                    outfile.write(prev_line)
                    write_line = True

                if write_line:
                    outfile.write(line)

                prev_line = line

    print('file written')

if __name__ == "__main__":
    make_internal_hex()
