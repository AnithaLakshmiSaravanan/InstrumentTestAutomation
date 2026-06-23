# -*- coding: utf-8 -*-
"""
Created on 23 Aug 2018

@author: NHO
"""
from __future__ import absolute_import
from framework.test.nottest import nottest


from framework.assay_general.TR_File import TestResultFile
from framework.test.test import BaseTestCase
from framework.assay_general.Serial_Output import SerialOutput


@nottest
class TestResultList(SerialOutput):
    """
        This class extends the cleaned serial output from the "tr list"
        command, provides a list of available test results files.
        The list will contain no duplicate entries.
    """

    def __init__(self):
        trlStr = BaseTestCase.wait_for_serial_output("TYPE:tr, STATUS:OK_STATUS",
                                                     timeout=5,
                                                     wrapped_command="tr list")

        super(TestResultList, self).__init__(trlStr)
        self.trl_str = self.serial_string
        self._extract_results_list()

    def _extract_results_list(self):
        trset = set([])

        trlist = self.trl_str.split("\n")

        for line in trlist:
            if "TR:" in line:
                token_list = line.split(":")
                trset.add(token_list[1])

        self.trl_list = list(trset)

    def get_list_of_results(self):
        return self.trl_list

    def get_last_result(self):
        """
        Determine the most recent test result and then get its contents
        @return: TestResultFile object
        """
        tr_latest = sorted(self.get_list_of_results())[-1]
        return TestResultFile(tr_latest)

    def get_last_result_number(self):
        """
        @return: str: Sequence number of most recent result
        """
        return sorted(self.get_list_of_results())[-1]
