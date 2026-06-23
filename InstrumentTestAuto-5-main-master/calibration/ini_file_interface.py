"""
Created on 15 Mar 2021

@author: NickHolt
"""
from __future__ import absolute_import

import socket

import six.moves.configparser
import os
import logging

from framework.aws.aws import Aws
from framework.config.config import PER_UUT_CONFIG, AWS_CONFIG_FOLDER


class ini_file_updater(object):
    """
    An Update class for the local uut_config file
    """
    def setup(self):
        self.cfp = six.moves.configparser.ConfigParser()
        self.cfp.optionxform = str

    def uut_config_read(self):
        if os.path.exists(PER_UUT_CONFIG):
            self.cfp.read(PER_UUT_CONFIG)

    def cfg_field_update(self, section, key, value):
        assert isinstance(value,
                          str), "cfg_field_update::value ({}) for the UUT Config file needs to be a string".format(
            value)

        if not self.cfp.has_section(section):
            self.cfp.add_section(section)

        self.cfp.set(section, key, value)

    def cfg_field_read(self, section, key, default=None):
        if not self.cfp.has_section(section):
            return default

        if not self.cfp.has_option(section, key):
            return default

        return self.cfp.get(section, key)

    def uut_config_write(self):
        logging.info(f"[ini_file_updater.uut_config_write] PER_UUT_CONFIG = {PER_UUT_CONFIG}")
        with open(PER_UUT_CONFIG, "w") as cff:
            self.cfp.write(cff)
        aws_path = "{}/{}/uut_config.ini".format(AWS_CONFIG_FOLDER, socket.gethostname())
        Aws.upload(
            PER_UUT_CONFIG,
            aws_path)
