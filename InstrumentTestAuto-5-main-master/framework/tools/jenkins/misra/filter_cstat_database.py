#!/bin/sh
''''which python3 >/dev/null 2>&1 && exec python3 "$0" "$@" # '''
''''which python >/dev/null 2>&1 && exec python "$0" "$@" # '''
''''exec echo "Error: I can't find python anywhere"    # '''

from __future__ import absolute_import
from __future__ import print_function
import sqlite3
import subprocess
import sys
from os.path import dirname


def main(filename):
    conn = sqlite3.connect(filename)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute(r'SELECT * FROM warnings where src_name like "%\code\src\gui\%" and warnings.warning_hash not in ' +
                   r'(select warning_hash from warnings_meta where meta_value = 1) ' +
                   r'order by file_name,cast(line_num as INTEGER) asc')

    count_warnings = 0

    while True:
        row = cursor.fetchone()
        if row is None:
            break

        split_name = row['file_name'].split('\\code\\src\\gui\\')
        if len(split_name) < 2:
            continue

        filename = split_name[1]

        if 'generated' in row['file_name']:
            continue

        print('{}:{}\t{}\t{}'.format(filename, row['line_num'], row['property_id'], row['msg']))
        count_warnings += 1

    print('Total amount: {}'.format(count_warnings))

    return count_warnings


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: {} <path-to cstat.db>'.format(sys.argv[0]))
        exit(1)

    exit(255 if main(sys.argv[1]) > 0 else 0)
