r"""
Parse output report from IAR Workbench C-Stat in order to discover and High severity items so that we can fail the
build; finding at least one High severity item will result in a non-zero exit code.

Rather than invoking iarbuild with the -build flag, invoke it with -cstat_clean initially and then -cstat_analyze. This
will generate a database of analysed code at:

%FREYA_GIT_REPO%\8256_pociMcu_f7_compatible\8256_9536_pociFirmware\Debug\Obj\cstat.db

An HTML report (which is required by this script) can be generated from this as follows:

> ireport --db %FREYA_GIT_REPO%\8256_pociMcu_f7_compatible\8256_9536_pociFirmware\Debug\Obj\cstat.db
          --full --output misra_report.html --project 8256_9521_pociFirmware

Then this script can be invoked as follows:

> python parse_misra_report.py -r misra_report.html

Created on 15 Mar 2019

@author Dan Hagon
"""

from __future__ import absolute_import
from __future__ import print_function
import argparse
import re
import sys
from xml.etree import ElementTree as ET

parser = argparse.ArgumentParser()
parser.add_argument("-r", "--report", help="Name of file containing HTML-formatted report")
args = parser.parse_args()

high_severity_issues_found = False

# Find all the tables that are likely to contain Severity classes.
table_regex = re.compile(r'<table id="full-messages-[0-9]+" class="tablesorter">.*?</table>',
                         re.DOTALL | re.MULTILINE)

with open(args.report) as f:

    report_contents = f.read()

    for raw_table in re.findall(table_regex, report_contents):

        # Simple fix for HTML formatting issue in original report file.
        raw_table = raw_table.replace("&", "&amp;")

        try:
            parsed_table = ET.XML(raw_table)
        except ET.ParseError as e:
            print(e, file=sys.stderr)
            continue

        # Check our assumption about the contents of column 5.
        assert parsed_table.findall("thead/tr/th[4]/strong")[0].text == "Severity"

        count = 0
        for table_data in parsed_table.findall("tr/td[4]"):

            if table_data.text == "High":
                print("High severity issue found in {}".format(
                    parsed_table.find("tr[{}]/td[1]".format(count + 1)).text), file=sys.stderr)
                high_severity_issues_found = True

            count = count + 1

if high_severity_issues_found:
    exit(1)
else:
    exit(0)
