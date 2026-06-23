from __future__ import absolute_import
import csv
import os


class CsvWriter:
    __ALLOWED_PATH_VARS = {
        "WORKSPACE": ".",
        "HOME": "/home/pi",
    }

    def __init__(self, csv_path):
        """

        @param csv_path: str - the path to the CSV file to write into
        """
        for varname, default_value in self.__ALLOWED_PATH_VARS.items():
            csv_path = csv_path.replace("${}".format(varname), os.getenv(varname, default_value))

        self._csv_fh = open(csv_path, 'a')
        self._csv_writer = csv.writer(self._csv_fh)

    def csv_write_data(self, _i, _d, *values):
        # Unused params are present to support being used as a directive handler
        """ Basic CSV writing directive

        @param _i : unused

        @param _d : unused

        @param values : list[str] - values in-order to write as a single CSV row
        """
        self._csv_writer.writerow(values)
