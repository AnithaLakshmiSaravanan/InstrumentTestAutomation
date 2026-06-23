'''
Created on 11 Nov 2019

@author: mpg

Test routine for NFC module when connected to a Windows PC. 
Debug use only, not intended for use by RPi CI rig. 

'''

from __future__ import absolute_import
from __future__ import print_function
import os
import sys

#adding this so the module can see "framework"
sys.path.append(os.path.abspath("..")) 

from framework.nfc.nfc_device import NfcDevice
from framework.nfc.nfc_device import NfcParams


''' This is test code'''
print("Write test code here...")

# when running on windows, update the parameters below. 
NfcParams.nfc_port = "COM60"
NfcParams.tag_data_path = "C:/Users/mpg/FreyaLocal/sw_Freya_V5_gh/gh_FreyaCI/freyaCI/framework/nfc/tag_files/"
new_tag_data_file = "valid_inr_tag_1000243.txt"

print(NfcParams.nfc_port)
print(NfcParams.tag_data_path)

target_port = NfcParams.nfc_port     # should be of the format '/dev/ldx_nfc'

print('*********************************************')
print('*** Test NFC Programmer - Start')

print('*********************************************')
test_name = 'Test NFC Programmer 1/5: Assigning com port'
print('*** {}'.format(test_name))
nfc = NfcDevice('hello nfc')
result = nfc.initialise_driver(target_port)
print('NFC target port = {}'.format(target_port))
print('NFC result = {}'.format(result))
# add list of available ports here. 
assert result, "Error during {}".format(test_name)

print('*********************************************')
test_name = 'Test NFC Programmer 2/5: Check NFC module comms (sleep command)'
print('*** {}'.format(test_name))
result = nfc.program_tag('s')
print('NFC result = {}'.format(result))
assert result, "Error during {}".format(test_name)

print('*********************************************')
test_name = 'Test NFC Programmer 3/5: Format tag command'
print('*** {}'.format(test_name))
result = nfc.program_tag('f')
print('NFC result = {}'.format(result))
assert result, "Error during {}".format(test_name)

print('*********************************************')
test_name = 'Test NFC Programmer 4/5: Write tag command'
print('*** {}'.format(test_name))
result = nfc.program_tag('w', new_tag_data_file)
print('NFC result = {}'.format(result))
assert result, "Error during {}".format(test_name)

print('*********************************************')
test_name = 'Test NFC Programmer 5/5: Verify tag command (tag read vs expected)'
print('*** {}'.format(test_name))
result = nfc.program_tag('v', new_tag_data_file)
print('NFC result => {}'.format(result))
assert result, "Error during {}".format(test_name)

print('*********************************************')
print("*** NFC Test Finished")
print('*********************************************')

'''
env_var = os.environ
print("Current Environment Variables")
for i in dict(env_var):
    print i


env_var_dict = dict(env_var)

searchkey = "HOMEDRIVE"
print(searchkey)
if env_var_dict.has_key(searchkey):
    print "has key"
else:
    print "no key"
    
searchkey = "WORKSPACE"
print(searchkey)
if env_var_dict.has_key(searchkey):
    print "has key"
else:
    print "no key"

print "printing HOMEDRIVE ["
print os.environ['HOMEDRIVE']
print "]"
'''

