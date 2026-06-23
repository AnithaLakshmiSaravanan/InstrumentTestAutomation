
from __future__ import print_function
INFILE_DEFAULT_PATH = '8256_9536_pociFirmware.hex'
OUTFILE_DEFAULT_PATH = 'firmware_ext.hex'
EXTERNAL_ADDRESS_START = ':0200000460009A'
EXTERNAL_ADDRESS_START_LINE_LENGTH = 17
TERMINATOR = ':00000001FF'
PROGRAM_START = ':04000005'

# Note these are dependant on OS
TERMINATOR_LINE_LENGTH = 13
PROGRAM_START_LINE_LENGTH = 21


# :TODO:: This is a quick dirty script and can be improved to be less brittle
# File pathing etc should be on command line
def make_external_hex(infile_path=INFILE_DEFAULT_PATH, outfile_path=OUTFILE_DEFAULT_PATH):

    write_line = False
    with open(infile_path, 'r') as infile:
        with open(outfile_path, 'w+') as outfile:
            for line in infile:
                if EXTERNAL_ADDRESS_START in line and len(line) == EXTERNAL_ADDRESS_START_LINE_LENGTH:
                    print('Found start of external memory')
                    write_line = True

                if PROGRAM_START in line and len(line) == PROGRAM_START_LINE_LENGTH:
                    print('program start address skipped')
                    write_line = False

                if TERMINATOR in line and len(line) == TERMINATOR_LINE_LENGTH:
                    print('found terminator')
                    write_line = True

                if write_line:
                    outfile.write(line)

    print('file written')

if __name__ == "__main__":
    make_external_hex()
