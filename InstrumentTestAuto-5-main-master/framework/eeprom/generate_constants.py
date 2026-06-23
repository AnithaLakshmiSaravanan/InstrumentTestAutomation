"""
If S-RD-DOUT-00296 is updated you can run this script with downloaded xlsx as an argument and it will regenerate constants
"""

import sys
import pandas
import pprint
excel_file = sys.argv[1]

header = '''
"""
EEPROM_DEFINITION generated from {} by {}
"""

# Handle nan
nan = None

'''.format(excel_file, sys.argv[0])

df = pandas.read_excel(excel_file, sheet_name='Details', header=2)
df.columns = [col.replace('\n', '') for col in df.columns]
pd = df.to_dict(orient='records')
pp = pprint.PrettyPrinter(indent=4)
with open("w", "eeprom_constants.py") as f:
    f.write(header)
    f.write("EEPROM_DEFINITION = {}".format(pp.pformat(pd)))
