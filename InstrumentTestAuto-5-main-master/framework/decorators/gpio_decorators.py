'''
Created on 5 Jul 2020

@author: NickHolt
'''
from __future__ import absolute_import
def ci_main_board_present(func):
    '''
        This decorator will allow the function to run if the CI Main Board is present,
        otherwise it will block it's execution and return None
    '''
    def wrapper(*args, **kwargs):
        board_there = getattr(args[0], "ci_board_present", False)
        
        if board_there:
            return func(*args, **kwargs)
        else:
            return None
    
    return wrapper


def ci_main_board_absent(func):
    '''
        This decorator will allow the function to run if the CI Main Board is absent,
        otherwise it will block it's execution and return None
    '''
    def wrapper(*args, **kwargs):
        board_there = getattr(args[0], "ci_board_present", True)
        if not board_there:
            return func(*args, **kwargs)
        else:
            return None
    
    return wrapper


if __name__ == '__main__':
    '''
    Verification Code below here will run only if called directly rather than imported
    ''' 
    import logging
    
    class main_test():
        # create logger
        logger = logging.getLogger('simple_example')
        logger.setLevel(logging.DEBUG)
        
        ci_board_present = False
        
        # create console handler and set level to debug
        ch = logging.StreamHandler()
        ch.setLevel(logging.DEBUG)
        
        # create formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # add formatter to ch
        ch.setFormatter(formatter)
        
        # add ch to logger
        logger.addHandler(ch)
        
        
        @ci_main_board_present
        def main(self, dummy="Test"):
            self.logger.info("This is the main function being called")
            self.logger.info("{0}! {0}! {0}!".format(dummy))
        
        
        @ci_main_board_absent
        def alternate(self, dummy="Test"):
            self.logger.info("This is the alternate function being called")
            self.logger.info("{0}! {0}! {0}!".format(dummy))

    x = main_test()
    x.main()
    x.alternate()

