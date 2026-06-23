'''
Handler functions used for manipulating binary files.
'''

DEFAULT_ERROR = 'Execution Failure or Exception during File Read.'

def Peek_Data_Length(file_path):
    '''
    Returns an error string and the size of the file in bytes.
    - error string = "" if no error
    - file size = 0 if error during read.
    '''
    last_error = DEFAULT_ERROR
    byte_count = 0

    # check the file exists.
    try:
        file_handle = open(file_path)  # try and open the file.
    #except FileNotFoundError:
    except:
        last_error = "!!Error cannot find file " + file_path
        return last_error, byte_count

    # read the length of the file
    file_handle.seek(0, 2)         # move read position 0 butes from the end.
    byte_count = file_handle.tell() # get the current position of read pointer.
    last_error = ""
    return last_error, byte_count

def Read_File(file_path, MAX_SIZE = 1000000):
    '''
    Pass in:
    - string of the file path 
    - (optional) MAX_SIZE if file to read in bytes - to prevent an excessivly large file being accidently read
    Returns an error string and a list of bytes read from the file."
    - error string = "" if no error
    - file_bytes = list of bytes if read is successful
    - debug string = string of additional text which may be useful for debug output (file path, size 
    '''
    last_error = DEFAULT_ERROR
    read_bytes = bytearray()       # instantiate a clear byte array
    debug_string = "Opening file:\r\n{}\r\n".format(file_path)

    # check the file length 
    file_length = 0
    file_error, file_length = Peek_Data_Length(file_path)
    if (file_error != ""):
        last_error = "!!Error opening file !!"
        return last_error, read_bytes, debug_string        
    debug_string += "  file size = {} bytes\r\n".format(str(file_length))
    if (file_length > MAX_SIZE):
        last_error = "!!Error source file is too large. Max of {} bytes !!".format(str(MAX_SIZE))
        return last_error, read_bytes, debug_string

    # try opening the file for read
    try:
        file_handle = open(file_path, 'rb')  # open the file in binary mode to avoid 0x1A early exit from file
        #https://stackoverflow.com/questions/405058/line-reading-chokes-on-0x1a
    except:
        last_error = "!!Error cannot find file " + file_path
        return last_error, read_bytes, debug_string
              
    # read in the bytes.
    read_bytes = bytearray(file_handle.read())

    last_error = ''  # no errors during read.
    return last_error, read_bytes, debug_string
