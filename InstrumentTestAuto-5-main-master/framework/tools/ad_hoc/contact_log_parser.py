
target = """FLLOG #11 80-1000MHz 10v_m OK.txt"""
output = "parsed {!s} .csv".format(target)
interim_file = 'interim.txt'


log_events_token = 'EVENT:{SOURCE:INS, ID:130'
start_item = "ECHEM CONTACTS :{ "
end_item = ',}}}}'
contact_token = 'CONTACT['
raw_events = []
events = []

CR = '\n'
COMMAND_START = '\x02'
COMMAND_TERMINATOR = '\x03'


with open(target, 'r') as infile:
    data = infile.read()
    data = data.split('\n\r')

    for item in data:

        if log_events_token in item:
            item = item[item.find(start_item) +
                        len(start_item):item.find(end_item)]

            split_item = item.split(contact_token)
            clean_1 = split_item[1:]
            raw_events.append(clean_1)

    with open(output, 'w+') as outfile:

        for event in raw_events:
            for contact in event:

                clean_2 = contact.replace(' ,}', '')
                clean_3 = clean_2.replace(']:{=', ' ')
                clean_4 = clean_3.replace('  ', ' ')
                clean_5 = clean_4.replace(' ', ',')
                clean_6 = clean_5.replace(',0,', '0,')

                outfile.write(clean_6)

            outfile.write(CR)
