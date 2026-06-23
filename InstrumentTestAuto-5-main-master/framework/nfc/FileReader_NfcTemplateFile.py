'''
Handler functions used for manipulating the NFC card template files.
'''
class Nfc_Data_File:
    '''
    struct style container for a single nfc data file
    holds file_id, communication_node_byte, access_mode_uint16 and file path variables.
    '''
    file_id = 0
    communication_mode_byte = 0x00
    access_mode_uint16 = 0x0000
    file_path = ''
    
    def print_csv(self):
        '''
        returns a comma separated stringified version of all the members of nfc_data_file
        '''
        line_to_print = str(self.file_id) + ',' + hex(self.communication_mode_byte) + ',' + hex(self.access_mode_uint16) + ',' + self.file_path
        return line_to_print


class FileReader_NfcTemplateFile:
    '''
    NFC Template File reader and container for NFC data files.
    - Use Read_file to extract a list of nfc data files
    - this class will then hold those data files as a list of nfc_data_file objects.
    '''

    EXPECTED_CSV_ELEMENTS = 4      # number of comma separated elements we expect to find on a line.
    DEFAULT_ERROR = 'Execution Failure or Exception during File Read.'

    def __init__(self, file_dir, file_name):
        self.template_file_dir = file_dir
        self.template_file_name = file_name
        self.nfc_data_files = []


    def read_file(self):
        '''
        Reads a template file for list of nfc data files
        Then imports those files
        '''
        last_error = self.DEFAULT_ERROR
        self.nfc_data_files = []

        # check the file exists.
        try:
            file_path = self.template_file_dir + self.template_file_name
            self.file_handle = open(file_path)  # try and open the file.        
        except:  #FileNotFoundError:
            last_error = "!!Error cannot find file " + file_path
            return last_error

        line_number = 0
        data_line_count = 0

        while True:
            next_line = self.file_handle.readline()
            if (next_line == ''):   # if EOF (end of file reached)..
                break               # ..exit the read loop.
            line_number += 1        # valid line so increment the line count
            command_line = next_line.split('#')[0]  # split off and discard comments
            command_line = command_line.strip()     # strip away any leading or trailing whitespace            
            if (command_line != ''):                
                data_elements = command_line.split(',')
                if (len(data_elements) != self.EXPECTED_CSV_ELEMENTS):
                    last_error = "!!Error on line " + str(line_number) + ", Expected " + str(self.EXPECTED_CSV_ELEMENTS) + " comma separated elements per line but found " + str(len(data_elements))
                    return last_error

                parsed_file_id = 0
                try:
                    parsed_file_id = int(data_elements[0], 0)
                except:
                    last_error = "!!Error on line " + str(line_number) + ", fileId number 0-255 read as '" + data_elements[0] + "'"
                    return last_error
                
                parsed_communication_mode = 0
                try:
                    parsed_communication_mode = int(data_elements[1], 0)
                except:
                    last_error = "!!Error on line " + str(line_number) + ", Communication mode should be a byte in hex format. Read as '" + data_elements[1] + "'"
                    return last_error

                parsed_access_mode = 0
                try:
                    parsed_access_mode = int(data_elements[2], 0)
                except:
                    last_error = "!!Error on line " + str(line_number) + ", Access mode should be a uint16 in hex format. Read as '" + data_elements[2] + "'"
                    return last_error

                parsed_file_path = self.template_file_dir + data_elements[3].strip()    # file path is relative to template file directory, and clear any whitespace from file path. 
                try:
                    file_handle = open(parsed_file_path)  # try and open the file.
                    file_handle.close()
                except:
                    last_error = "!!Error on line " + str(line_number) + ", cannot find file (need whole path): " + parsed_file_path
                    return last_error

                data_line_count += 1                

                data_file = Nfc_Data_File()
                data_file.file_id = parsed_file_id
                data_file.communication_mode_byte = parsed_communication_mode
                data_file.access_mode_uint16 = parsed_access_mode
                data_file.file_path = parsed_file_path
                self.nfc_data_files.append(data_file)

            # end if command line
        # end while lines in file
               
        last_error = ''
        return last_error
