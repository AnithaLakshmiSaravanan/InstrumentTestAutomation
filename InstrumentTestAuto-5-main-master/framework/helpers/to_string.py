class to_string:
    '''
    Helper functions for converting data structures to nicely presented strings. e.g. byte array's 
    all functions are @staticmethod (or @classmethod) so no instance is required to use
    '''
        
    @staticmethod
    def hex_string(word, number_of_digits=2, prefix = '', suffix = ''):
        '''Converts an integer to a pretty printed hex based string. 
        
        Parameters: 
        word (int): Input integer to convert to a string. 
        number_of_digits (int): optional - Number of Hex 'digits' to return. defaults as 2 digits. 
        prefix (string): optional - will be added as a prefix to the string result, e.g. might choose '0x'
        suffix (string): optional - will be added as a suffix to the string result, e.g. might choose ','

        Returns: 
        string: the hex formatted result. 

        Examples:
        hex_string(1, 4), result = '0001'
        hex_string(100, 2, '0x'), result = '0x64'
        '''
        hex_string = prefix
        hex_lookup = ['0','1','2','3','4','5','6','7','8','9','A','B','C','D','E','F']
        word_int = int(word)
        while (number_of_digits > 0):
            highest_nibble = word_int >>  ((number_of_digits-1) * 4)
            highest_nibble = highest_nibble % 16
            hex_string = hex_string + hex_lookup[highest_nibble]
            number_of_digits -= 1
        # loop
        hex_string = hex_string + suffix
        return hex_string
    
    @classmethod
    def pretty_print_byte_array(cls, bytes_to_print):
        '''Converts an byte array to a pretty printed hex based string.
        Output format is lines of 16 bytes hex format bytes, with an address marker at the start of each line.
        
        Parameters: 
        bytes_to_print (byte[]): Input byte array to convert to a string.

        Returns: 
        string: the hex formatted result, with embedded CRLF for newlines.

        Example:
        pretty_print_byte_array({array of 17 bytes 16 to 38})
        result =
        '0000: 10 11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F \r\n
        0010: 20 21 22 23 24 25 26\r\n'
        
        '''
        string_to_print = ''
        byte_count = 0
        while (byte_count < len(bytes_to_print)):
            # 1. some line formatting for presentation
            if ((byte_count % 16) == 0):          # if the start of a memory block....
                if (byte_count != 0):             # .. But not the first one) 
                    string_to_print += '\r\n'     # .. .. move to a new line. 
                string_to_print += cls.hex_string(byte_count, 4, '  0x', ': ') # print the current block address
            # 2. for every memory byte print the hex value
            string_to_print += cls.hex_string(bytes_to_print[byte_count], 2, '', ',')            
            byte_count += 1       # increment and loop                
        return string_to_print
        