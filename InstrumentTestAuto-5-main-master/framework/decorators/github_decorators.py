'''
Created on 27 May 2020

@author: NickHolt

This is a function decorator which will capture a GitHubEXception, and if it is 503 (Server Temporarily Unavailable),
will wait for 20 seconds (RETRY_TIMEOUT) and retry. It will retry a maximum of 5 times (set as MAX_RETRIES)

This decorator:
    - works ONLY within a class, and
    - args[0] MUST be a class instance variable (self) and
    - the class is expected to have a 'logger' variable for python logging
'''
from __future__ import absolute_import
from github.GithubException import GithubException
from time import sleep

MAX_RETRIES = 5
RETRY_TIMEOUT = 20

def github_retry(func):
    
    def wrapper(*args, **kwargs):
        try:
            if "retry" in kwargs:
                largs = {i:kwargs[i] for i in kwargs if i!='retry'}
                retVal = func(*args, **largs)
            else:
                retVal = func(*args, **kwargs)
        except GithubException as e:
            if "retry" not in kwargs:
                kwargs["retry"] = MAX_RETRIES
            
            if e.status == 503:
                if kwargs["retry"]:
                    args[0].logger.info("HTTP Error 503 from Github.com - retrying in {} seconds".format(RETRY_TIMEOUT))
                    sleep(RETRY_TIMEOUT)
                    
                    kwargs["retry"] -= 1
                    retVal = wrapper(*args, **kwargs)
                else:
                    raise e
            else:
                raise e
            
        return retVal
    
    return wrapper


if __name__== "__main__" :
    '''
    Verification Code below here will run only if called directly rather than imported
    ''' 
    import logging
    
    class main_test():
        # create logger
        logger = logging.getLogger('simple_example')
        logger.setLevel(logging.DEBUG)
        
        # create console handler and set level to debug
        ch = logging.StreamHandler()
        ch.setLevel(logging.DEBUG)
        
        # create formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # add formatter to ch
        ch.setFormatter(formatter)
        
        # add ch to logger
        logger.addHandler(ch)
        
        
        @github_retry
        def main(self, dummy="Test"):
            raise GithubException(503, "Output from Main: {}".format(dummy))
        
        @github_retry
        def my_parent(self, dummy="Test"):
            self.main(dummy)
        

    x = main_test()
    x.my_parent()
