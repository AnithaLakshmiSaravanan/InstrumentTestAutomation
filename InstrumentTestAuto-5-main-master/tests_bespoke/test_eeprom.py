'''
Created on 16th April 201CF1

@author: rlh
'''

from __future__ import absolute_import
from __future__ import print_function
from framework.test.test import BaseTestCase
import errno


class TestEeprom(BaseTestCase):


    ''' 
    Note on structure definition
    ============================
    Variable             Width 
    EM3, EM4             32 bytes wide, 
    BM2, IM2             4 bytes wide, 
    ID1 ... ID4          16 bytes wide
    ID5 ... ID7          4 bytes wide
    ID11                 4 bytes wide
    CF001 ... CF150      4 bytes wide
    remainder            2 bytes wide
    '''
    
    MyStructEeprom = { \
        'EM0'   : 0, 'EM1'    : 0,  'EM3'   : 0,  'EM4'  : 0, 
        'BM1'   : 0, 'BM2'    : 0, \
        'IM1'   : 0, 'IM2'    : 0, \
        'ID1'   : 0, 'ID2'    : 0,  'ID3'   : 0,  'ID4'  : 0,   'ID5'   : 0, \
        'ID6'   : 0, 'ID7'    : 0, ' ID8'   : 0,  'ID9'  : 0,   'ID10'  : 0, \
        'ID11'  : 0, 'ID12'   : 0, \
        'CF001' : 0,  'CF002' : 0,  'CF003' : 0,  'CF004' : 0,  'CF005' : 0, \
        'CF006' : 0,  'CF007' : 0,  'CF008' : 0,  'CF009' : 0,  'CF010' : 0, \
        'CF011' : 0,  'CF012' : 0,  'CF013' : 0,  'CF014' : 0,  'CF015' : 0, \
        'CF016' : 0,  'CF017' : 0,  'CF018' : 0,  'CF019' : 0,  'CF020' : 0, \
        'CF021' : 0,  'CF022' : 0,  'CF023' : 0,  'CF024' : 0,  'CF025' : 0, \
        'CF026' : 0,  'CF027' : 0,  'CF028' : 0,  'CF029' : 0,  'CF030' : 0, \
        'CF031' : 0,  'CF032' : 0,  'CF033' : 0,  'CF034' : 0,  'CF035' : 0, \
        'CF036' : 0,  'CF037' : 0,  'CF038' : 0,  'CF039' : 0,  'CF040' : 0, \
        'CF041' : 0,  'CF042' : 0,  'CF043' : 0,  'CF044' : 0,  'CF045' : 0, \
        'CF046' : 0,  'CF047' : 0,  'CF048' : 0,  'CF049' : 0,  'CF050' : 0, \
        'CF051' : 0,  'CF052' : 0,  'CF053' : 0,  'CF054' : 0,  'CF055' : 0, \
        'CF056' : 0,  'CF057' : 0,  'CF058' : 0,  'CF059' : 0,  'CF060' : 0, \
        'CF061' : 0,  'CF062' : 0,  'CF063' : 0,  'CF064' : 0,  'CF065' : 0, \
        'CF066' : 0,  'CF067' : 0,  'CF068' : 0,  'CF069' : 0,  'CF070' : 0, \
        'CF071' : 0,  'CF072' : 0,  'CF073' : 0,  'CF074' : 0,  'CF075' : 0, \
        'CF076' : 0,  'CF077' : 0,  'CF078' : 0,  'CF079' : 0,  'CF080' : 0, \
        'CF081' : 0,  'CF082' : 0,  'CF083' : 0,  'CF084' : 0,  'CF085' : 0, \
        'CF086' : 0,  'CF087' : 0,  'CF088' : 0,  'CF089' : 0,  'CF090' : 0, \
        'CF091' : 0,  'CF092' : 0,  'CF093' : 0,  'CF094' : 0,  'CF095' : 0, \
        'CF096' : 0,  'CF097' : 0,  'CF099' : 0,  'CF099' : 0,  'CF100' : 0, \
        'CF001' : 0,  'CF102' : 0,  'CF103' : 0,  'CF104' : 0,  'CF105' : 0, \
        'CF106' : 0,  'CF107' : 0,  'CF108' : 0,  'CF109' : 0,  'CF110' : 0, \
        'CF111' : 0,  'CF112' : 0,  'CF113' : 0,  'CF114' : 0,  'CF115' : 0, \
        'CF116' : 0,  'CF117' : 0,  'CF118' : 0,  'CF119' : 0,  'CF120' : 0, \
        'CF121' : 0,  'CF122' : 0,  'CF123' : 0,  'CF124' : 0,  'CF125' : 0, \
        'CF126' : 0,  'CF127' : 0,  'CF128' : 0,  'CF129' : 0,  'CF130' : 0, \
        'CF131' : 0,  'CF132' : 0,  'CF133' : 0,  'CF134' : 0,  'CF135' : 0, \
        'CF136' : 0,  'CF137' : 0,  'CF138' : 0,  'CF139' : 0,  'CF140' : 0, \
        'CF141' : 0,  'CF142' : 0,  'CF143' : 0,  'CF144' : 0,  'CF145' : 0, \
        'CF146' : 0,  'CF147' : 0,  'CF148' : 0,  'CF149' : 0,  'CF150' : 0 }
    
        
    EEPROM_FILE = r'..\data\2018-02-02_11_50_49_EE.DAT'
    
    def test_eeprom(self):
        '''
        Read a data file from pathfilename CONSTANT defined
        place the data into the eeprom structure that be dynamically accessed
        '''
        try:
            with open(self.EEPROM_FILE, 'rb') as fs:
                self.MyStructEeprom['EM0'] = fs.read(2)
                self.MyStructEeprom['EM1'] = fs.read(2)
                self.MyStructEeprom['EM2'] = fs.read(2)
                self.MyStructEeprom['EM3'] = fs.read(32)
                self.MyStructEeprom['EM4'] = fs.read(32)
                self.MyStructEeprom['BM1'] = fs.read(2)
                self.MyStructEeprom['BM2'] = fs.read(4)      
                self.MyStructEeprom['IM1'] = fs.read(2)
                self.MyStructEeprom['IM2'] = fs.read(4)
                spare = fs.read(174)
                self.MyStructEeprom['ID1'] = fs.read(16)
                self.MyStructEeprom['ID2'] = fs.read(16)
                self.MyStructEeprom['ID3'] = fs.read(16)
                self.MyStructEeprom['ID4'] = fs.read(16)
                self.MyStructEeprom['ID5'] = fs.read(4)                      
                self.MyStructEeprom['ID6'] = fs.read(4)                      
                self.MyStructEeprom['ID7'] = fs.read(4)                      
                self.MyStructEeprom['ID8'] = fs.read(4)                              
                self.MyStructEeprom['ID9'] = fs.read(2)             
                self.MyStructEeprom['ID10'] = fs.read(2)             
                self.MyStructEeprom['ID11'] = fs.read(4)             
                self.MyStructEeprom['ID12'] = fs.read(2)             
                self.MyStructEeprom['ID13'] = fs.read(2)             
                self.MyStructEeprom['CF001'] = fs.read(4)             
                self.MyStructEeprom['CF002'] = fs.read(4)             
                self.MyStructEeprom['CF003'] = fs.read(4)             
                self.MyStructEeprom['CF004'] = fs.read(4)             
                self.MyStructEeprom['CF005'] = fs.read(4)             
                self.MyStructEeprom['CF006'] = fs.read(4)             
                self.MyStructEeprom['CF007'] = fs.read(4)             
                self.MyStructEeprom['CF008'] = fs.read(4)                                  
                self.MyStructEeprom['CF009'] = fs.read(4)  
                self.MyStructEeprom['CF010'] = fs.read(4)  
                self.MyStructEeprom['CF011'] = fs.read(4)             
                self.MyStructEeprom['CF012'] = fs.read(4)             
                self.MyStructEeprom['CF013'] = fs.read(4)             
                self.MyStructEeprom['CF014'] = fs.read(4)             
                self.MyStructEeprom['CF015'] = fs.read(4)             
                self.MyStructEeprom['CF016'] = fs.read(4)             
                self.MyStructEeprom['CF017'] = fs.read(4)             
                self.MyStructEeprom['CF018'] = fs.read(4)                                  
                self.MyStructEeprom['CF019'] = fs.read(4)  
                self.MyStructEeprom['CF020'] = fs.read(4)  
                self.MyStructEeprom['CF021'] = fs.read(4)             
                self.MyStructEeprom['CF022'] = fs.read(4)             
                self.MyStructEeprom['CF023'] = fs.read(4)             
                self.MyStructEeprom['CF024'] = fs.read(4)             
                self.MyStructEeprom['CF025'] = fs.read(4)             
                self.MyStructEeprom['CF026'] = fs.read(4)             
                self.MyStructEeprom['CF027'] = fs.read(4)             
                self.MyStructEeprom['CF028'] = fs.read(4)                                  
                self.MyStructEeprom['CF029'] = fs.read(4)  
                self.MyStructEeprom['CF030'] = fs.read(4)  
                self.MyStructEeprom['CF031'] = fs.read(4)             
                self.MyStructEeprom['CF032'] = fs.read(4)             
                self.MyStructEeprom['CF033'] = fs.read(4)             
                self.MyStructEeprom['CF034'] = fs.read(4)             
                self.MyStructEeprom['CF035'] = fs.read(4)             
                self.MyStructEeprom['CF036'] = fs.read(4)             
                self.MyStructEeprom['CF037'] = fs.read(4)             
                self.MyStructEeprom['CF038'] = fs.read(4)                                  
                self.MyStructEeprom['CF039'] = fs.read(4)  
                self.MyStructEeprom['CF040'] = fs.read(4)  
                self.MyStructEeprom['CF041'] = fs.read(4)             
                self.MyStructEeprom['CF042'] = fs.read(4)             
                self.MyStructEeprom['CF043'] = fs.read(4)             
                self.MyStructEeprom['CF044'] = fs.read(4)             
                self.MyStructEeprom['CF045'] = fs.read(4)             
                self.MyStructEeprom['CF046'] = fs.read(4)             
                self.MyStructEeprom['CF047'] = fs.read(4)             
                self.MyStructEeprom['CF048'] = fs.read(4)                                  
                self.MyStructEeprom['CF049'] = fs.read(4)  
                self.MyStructEeprom['CF050'] = fs.read(4)  
                self.MyStructEeprom['CF051'] = fs.read(4)             
                self.MyStructEeprom['CF052'] = fs.read(4)
                self.MyStructEeprom['CF053'] = fs.read(4)             
                self.MyStructEeprom['CF054'] = fs.read(4)             
                self.MyStructEeprom['CF055'] = fs.read(4)             
                self.MyStructEeprom['CF056'] = fs.read(4)             
                self.MyStructEeprom['CF057'] = fs.read(4)             
                self.MyStructEeprom['CF058'] = fs.read(4)                                  
                self.MyStructEeprom['CF059'] = fs.read(4)  
                self.MyStructEeprom['CF060'] = fs.read(4)  
                self.MyStructEeprom['CF061'] = fs.read(4)             
                self.MyStructEeprom['CF062'] = fs.read(4)             
                self.MyStructEeprom['CF063'] = fs.read(4)             
                self.MyStructEeprom['CF064'] = fs.read(4)             
                self.MyStructEeprom['CF065'] = fs.read(4)             
                self.MyStructEeprom['CF066'] = fs.read(4)             
                self.MyStructEeprom['CF067'] = fs.read(4)             
                self.MyStructEeprom['CF068'] = fs.read(4)                                  
                self.MyStructEeprom['CF069'] = fs.read(4)  
                self.MyStructEeprom['CF070'] = fs.read(4)  
                self.MyStructEeprom['CF071'] = fs.read(4)             
                self.MyStructEeprom['CF072'] = fs.read(4)             
                self.MyStructEeprom['CF073'] = fs.read(4)             
                self.MyStructEeprom['CF074'] = fs.read(4)             
                self.MyStructEeprom['CF075'] = fs.read(4)             
                self.MyStructEeprom['CF076'] = fs.read(4)             
                self.MyStructEeprom['CF077'] = fs.read(4)             
                self.MyStructEeprom['CF078'] = fs.read(4)                                  
                self.MyStructEeprom['CF079'] = fs.read(4)  
                self.MyStructEeprom['CF080'] = fs.read(4)  
                self.MyStructEeprom['CF081'] = fs.read(4)             
                self.MyStructEeprom['CF082'] = fs.read(4)             
                self.MyStructEeprom['CF083'] = fs.read(4)             
                self.MyStructEeprom['CF084'] = fs.read(4)             
                self.MyStructEeprom['CF085'] = fs.read(4)             
                self.MyStructEeprom['CF086'] = fs.read(4)             
                self.MyStructEeprom['CF087'] = fs.read(4)             
                self.MyStructEeprom['CF088'] = fs.read(4)                                  
                self.MyStructEeprom['CF089'] = fs.read(4)  
                self.MyStructEeprom['CF090'] = fs.read(4)  
                self.MyStructEeprom['CF091'] = fs.read(4)             
                self.MyStructEeprom['CF092'] = fs.read(4)             
                self.MyStructEeprom['CF093'] = fs.read(4)             
                self.MyStructEeprom['CF094'] = fs.read(4)             
                self.MyStructEeprom['CF095'] = fs.read(4)             
                self.MyStructEeprom['CF096'] = fs.read(4)             
                self.MyStructEeprom['CF097'] = fs.read(4)             
                self.MyStructEeprom['CF098'] = fs.read(4)                                  
                self.MyStructEeprom['CF099'] = fs.read(4)  
                self.MyStructEeprom['CF100'] = fs.read(4)  
                self.MyStructEeprom['CF101'] = fs.read(4)             
                self.MyStructEeprom['CF102'] = fs.read(4)             
                self.MyStructEeprom['CF103'] = fs.read(4)             
                self.MyStructEeprom['CF104'] = fs.read(4)             
                self.MyStructEeprom['CF105'] = fs.read(4)             
                self.MyStructEeprom['CF106'] = fs.read(4)             
                self.MyStructEeprom['CF107'] = fs.read(4)             
                self.MyStructEeprom['CF108'] = fs.read(4)                                  
                self.MyStructEeprom['CF109'] = fs.read(4)  
                self.MyStructEeprom['CF110'] = fs.read(4)  
                self.MyStructEeprom['CF111'] = fs.read(4)             
                self.MyStructEeprom['CF112'] = fs.read(4)             
                self.MyStructEeprom['CF113'] = fs.read(4)             
                self.MyStructEeprom['CF114'] = fs.read(4)             
                self.MyStructEeprom['CF115'] = fs.read(4)             
                self.MyStructEeprom['CF116'] = fs.read(4)             
                self.MyStructEeprom['CF117'] = fs.read(4)             
                self.MyStructEeprom['CF118'] = fs.read(4)                                  
                self.MyStructEeprom['CF119'] = fs.read(4)  
                self.MyStructEeprom['CF120'] = fs.read(4)  
                self.MyStructEeprom['CF121'] = fs.read(4)             
                self.MyStructEeprom['CF122'] = fs.read(4)             
                self.MyStructEeprom['CF123'] = fs.read(4)             
                self.MyStructEeprom['CF124'] = fs.read(4)             
                self.MyStructEeprom['CF125'] = fs.read(4)             
                self.MyStructEeprom['CF126'] = fs.read(4)             
                self.MyStructEeprom['CF127'] = fs.read(4)             
                self.MyStructEeprom['CF128'] = fs.read(4)                                  
                self.MyStructEeprom['CF129'] = fs.read(4)  
                self.MyStructEeprom['CF130'] = fs.read(4)  
                self.MyStructEeprom['CF131'] = fs.read(4)             
                self.MyStructEeprom['CF132'] = fs.read(4)             
                self.MyStructEeprom['CF133'] = fs.read(4)             
                self.MyStructEeprom['CF134'] = fs.read(4)             
                self.MyStructEeprom['CF135'] = fs.read(4)             
                self.MyStructEeprom['CF136'] = fs.read(4)             
                self.MyStructEeprom['CF137'] = fs.read(4)             
                self.MyStructEeprom['CF138'] = fs.read(4)                                  
                self.MyStructEeprom['CF139'] = fs.read(4)  
                self.MyStructEeprom['CF140'] = fs.read(4)  
                self.MyStructEeprom['CF141'] = fs.read(4)             
                self.MyStructEeprom['CF142'] = fs.read(4)             
                self.MyStructEeprom['CF143'] = fs.read(4)             
                self.MyStructEeprom['CF144'] = fs.read(4)             
                self.MyStructEeprom['CF145'] = fs.read(4)             
                self.MyStructEeprom['CF146'] = fs.read(4)             
                self.MyStructEeprom['CF147'] = fs.read(4)             
                self.MyStructEeprom['CF148'] = fs.read(4)                                  
                self.MyStructEeprom['CF149'] = fs.read(4)  
                self.MyStructEeprom['CF150'] = fs.read(4)  
                print('read completed')
                
        except (OSError, IOError) as e: # FileNotFoundError does not exist on Python < 3.3
            if getattr(e, 'errno', 0) == errno.ENOENT:
                # file not found
                print('file not found %s'%(self.EEPROM_FILE))
