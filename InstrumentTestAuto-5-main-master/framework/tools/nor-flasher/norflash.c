/******************************************************************************
* @file    norflash.c
* @author  Team Consulting
* @version 1.0.0
* @date    22 Nov 2017
* @brief   Linux external NOR flashing utility
*****************************************************************************/



#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <stdint.h>
#include "stlink.h"

// the compile line for this application on a Raspberry Pi is as follows:
//
// cc norflash.c -g -I/usr/include/libusb-1.0/ -L/usr/local/lib -l stlink -l usb-1.0 -o norflash 

// this is the address in target ram of the structure variable theFlashParams, taken from map file
#define THE_FLASH_PARAMS_ADDRESS		0x2002015c

// this is the address in target ram of function FlashEraseWriteEntry, taken from map file
#define FLASH_ERASE_WRITE_ENTRY_ADDRESS	0x20003b95

// this is the address in target ram of function FlashChecksumEntry, taken from map file
#define FLASH_CHECKSUM_ENTRY_ADDRESS	0x20003b9d

// these are the offsets in bytes in the structure variable theFlashParams of each structure member
#define BASE_PTR_OFFSET					0
#define COUNT_OFFSET					4
#define OFFSET_INTO_BLOCK_OFFSET		8
#define BUFFER_OFFSET					12
#define BLOCK_SIZE_OFFSET				16
#define RESULT_OFFSET				20

// these are ARM register numbers
#define ARM_PC_REGISTER					15
#define ARM_SP_REGISTER					13

// these are values for the STM32F7xx processor
#define RAM_START_ADDRESS 				0x20000000
#define NOR_FLASH_START_ADDRESS			0x60000000
#define EST_DOWNLOAD_BYTES_PER_S		75500

// this is a feature of the external NOR flash chip on the board
#define NOR_FLASH_BLOCK_SIZE			0x20000 
#define NOR_ERASE_PATTERN 				0xff

// this is an area of ram on target above that used by the target flash loader app; see the target app linker script
#define RAM_BUFFER_AREA					0x20020200UL

// general defines
#define DUMP_FILENAME					"./dump.bin"

#ifndef FALSE
#define FALSE 							0
#endif

#ifndef TRUE
#define TRUE							1
#endif

#define VALUE_32K						32768
#define VALUE_64K						(2 * VALUE_32K)
#define VALUE_96K						(3 * VALUE_32K)
#define VALUE_128K						(4 * VALUE_32K)
#define VALUE_1M						(32 * VALUE_32K)

#define TIME_1MSEC						1000
#define TIME_ERASE_FULL_CHIP			52000


#if NOR_FLASH_BLOCK_SIZE % 0x4 > 0
#error "NOR_FLASH_BLOCK_SIZE not on word boundary"
#endif

static void stlink_fwrite_finalize(stlink_t *sl, stm32_addr_t addr);
static void usage(char *app_name);
static void write_flash_parameters(uint32_t block_number, uint32_t count, stlink_t* sl);
static uint32_t crc32(uint32_t crc, uint8_t *buf, size_t len);

/**
 * Calculate a CRC32 using RFC1952 method 
 * 
 * @param crc: seed value
 * @param len: length of data
 */
static uint32_t crc32(uint32_t crc, uint8_t *buf, size_t len)
{
	static uint32_t table[256];
	static int32_t have_table = 0;
	uint32_t rem;
	uint8_t octet;
	int32_t i, j;
	uint8_t *p, *q;
 
	if (have_table == 0) 
    {
		/* Calculate CRC table. */
		for (i = 0; i < 256; i++) 
        {
			rem = i;  /* remainder from polynomial division */
			for (j = 0; j < 8; j++) 
            {
				if (rem & 1) 
                {
					rem >>= 1;
					rem ^= 0xedb88320;
				} 
                else
                {
					rem >>= 1;
                }
			}
			table[i] = rem;
		}
		have_table = 1;
	}
 
	crc = ~crc;
	q = buf + len;
	for (p = buf; p < q; p++) 
    {
		octet = *p;  /* Cast to unsigned octet. */
		crc = (crc >> 8) ^ table[(crc & 0xff) ^ octet];
	}
	
	return ~crc;
}

/**
 * Write the values of the parameters data structure theFlashParams in target ram
 * 
 * @param block number: the 128kbyte block number, start of external flash is 0
 * @param count: bytes to be written
 * @param sl: open st-link connection
 */
static void write_flash_parameters(uint32_t block_number, uint32_t count, stlink_t* sl)
{
    uint32_t 	int_val;		// holds a variety of 32 bit integer values that are send to the ST-Link/V2 device


	// write base_ptr into theFlashParams  
	int_val=NOR_FLASH_START_ADDRESS + block_number * NOR_FLASH_BLOCK_SIZE;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + BASE_PTR_OFFSET, sizeof(int));

	// write count into theFlashParams  
	int_val=count;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + COUNT_OFFSET, sizeof(int));

	// write offset_into_block into theFlashParams  
	int_val=0;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + OFFSET_INTO_BLOCK_OFFSET, sizeof(int));

	// write *buffer into theFlashParams  
	int_val=RAM_BUFFER_AREA;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + BUFFER_OFFSET, sizeof(int));

	// write block_size into theFlashParams  
	int_val=NOR_FLASH_BLOCK_SIZE;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + BLOCK_SIZE_OFFSET, sizeof(int));		

	// Clear the result
	int_val=0;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + RESULT_OFFSET, 4);
}


static void stlink_wait_for_run_complete(stlink_t *sl)
{
	int result = 0;
	int index = 0;

	while (result == 0)
	{
		usleep(TIME_1MSEC);
		stlink_read_mem32(sl, THE_FLASH_PARAMS_ADDRESS + RESULT_OFFSET, 4);
		memcpy(&result, sl->q_buf, 4); 

		index ++;
		/* Max wait time for 52 seconds as per datasheet full chip erase time */
		if (index >= TIME_ERASE_FULL_CHIP)
		{
			stlink_exit_debug_mode(sl);
			stlink_close(sl);
			exit(-1);
		}
	}
}


/**
 * Starts the executable image loaded into target ram. The stack pointer and program counter 
 * are extracted from the beginning of the image just sent to ram and placed into SP and PC
 * registers using ST-Link commands. 
 * 
 * @param sl: open st-link connection
 * @param addr: address of start of executable image in ram
 */
static void stlink_fwrite_finalize(stlink_t *sl, stm32_addr_t addr) 
{
  uint32_t val;

  // Clear the result
	int int_val=0;
	memcpy(sl->q_buf, &int_val, sizeof(int));
	stlink_write_mem32(sl, THE_FLASH_PARAMS_ADDRESS + RESULT_OFFSET, 4);

    // set stack pointer
    stlink_read_debug32(sl, addr, &val);
    stlink_write_reg(sl, val, ARM_SP_REGISTER);
    
    // set PC to the reset routine
    stlink_read_debug32(sl, addr + sizeof(int), &val);
    stlink_write_reg(sl, val, ARM_PC_REGISTER);
    stlink_run(sl);

    stlink_wait_for_run_complete(sl);
}



/**
 * Display command line format
 * 
 * @param app_name: app name and path used to start this application from argv[0]
 */
static void usage(char *app_name)
{		
	fprintf(stderr, "Usage: %s [-v] [d] [-f <byte value>] -x <executable image filename> -n <NOR image filename>\n", app_name);	
	fprintf(stderr, "\nOptions:\n-f <byte value>\tFill all NOR flash with <byte value> only\n-d\t\tDump NOR flash image to binary file\n-v\t\tVerbose\nRequired:\n-x <filename>\tExecutable binary format image filename\n-n <filename>\tIntel hex file format NOR flash image filename\n");						
}

int main(int argc, char *argv[])
{
    stlink_t* 	sl;								// connection structure to the ST-Link/V2 device
    FILE 		*executable_image_fp;			// target executable image file pointer
    size_t 		executable_image_length;		// target executable image length
    int32_t 	option;							// used in command line option processing
    char 		*executable_filename;			// target executable image file name from command line
    char 		*nor_filename;					// NOR flash image filename from command line
    uint32_t 	verbose = FALSE;				// show debugging information from command line option
    uint32_t 	hex_file_parse_result;   		// success or error status from parsing hex file
	uint8_t	*NOR_image_data=NULL;			// pointer to buffer of data to be flashed into NOR, from hex file
	size_t 		NOR_image_length;				// length of the above data
	uint32_t	NOR_image_start;				// NOR image start taken from hex file
	uint32_t	NOR_blocks;						// number of whole blocks of data to write into NOR
	uint32_t	NOR_remainder;					// number of bytes to write into last block
	uint32_t 	blocks;							// block loop counter
	uint32_t 	fill = FALSE;					// fill with fill_byte but don't program
	uint32_t	fill_byte;						// byte value to fill memory with if this chosen
	uint32_t	nor_flash_image_crc;			// crc32 of nor flash image calculated here
	uint32_t 	target_crc32_value;				// crc32 of nor flash image calculated on target
	uint32_t 	dump=FALSE;						// if to dump the parsed hex file to a binary file
	uint32_t  function_complete;
	FILE 		*dump_file_fp;					// dump file pointer
        
	while ((option = getopt(argc, argv, "x:vf:n:d")) != -1) 
	{
		switch(option) 
		{
		case 'x':		// executable image filename command line argument
			executable_filename = optarg;
			break;
			
		case 'n':		// NOR flash image filename command line argument
			nor_filename = optarg;
			break;
			
		case 'f':		// fill
			sscanf(optarg, "%d", &fill_byte);
			fill = TRUE;
			break;
			
		case 'd':
			dump=TRUE;
			break;
			
		case 'v':		// verbose option command line argument
			verbose=TRUE;
			break;

		default:
			usage(argv[0]);
			exit(1);
		}
	}       
	
	// check filename parameters
	if(executable_filename==NULL || nor_filename==NULL)
	{
		usage(argv[0]);
		exit(1);
	}
	
	// check fill byte if specified as fill
	if(fill && fill_byte > 0xff)
	{
		usage(argv[0]);
		exit(1);
	}
    
    // open the st-link/v2 device
    sl = stlink_open_usb(0, 1, NULL);
    if (sl == NULL) 
    {
        fprintf(stderr, "Failed to open ST-Link/V2 device (the only type supported). Is it connected? Are you using an unsupported V1 device?\n");
        exit(1);
    }
	if(verbose)
	{    
		printf("ST-Link/V2 device opened.\n");
		if(fill)
		{
			printf("Filling with 0x%02X\n", fill_byte);
		}
	}
    
    // exit device firmware upgrade mode if st-link is in this mode
    if (stlink_current_mode(sl) == STLINK_DEV_DFU_MODE) 
    {
        if (stlink_exit_dfu_mode(sl)) 
        {
            fprintf(stderr, "Failed to exit DFU mode\n");
            goto on_error;
        }
    }

	// enter single wire debug mode
    if (stlink_current_mode(sl) != STLINK_DEV_DEBUG_MODE) 
    {
        if (stlink_enter_swd_mode(sl)) 
        {
            fprintf(stderr, "Failed to enter SWD mode\n");
            goto on_error;
        }
    }
	if(verbose)
	{    
		printf("Target SWD debug mode entered.\n");
	}    
    
    // halt the target core
    if (stlink_force_debug(sl)) 
    {
        fprintf(stderr, "Failed to halt the core\n");
        goto on_error;
    }
	if(verbose)
	{    
		printf("Target core halted.\n");
	}    
 
	// open the target ram executable image file
	executable_image_fp=fopen(executable_filename, "r");
	if (executable_image_fp==NULL)
	{
        fprintf(stderr, "Failed to open target executable image file\n");
        goto on_error;		
	}	
	if(verbose)
	{
		printf("Executable image file opened\n");
	}
	
	// get target executable image length
	fseek(executable_image_fp, 0L, SEEK_END);
	executable_image_length=ftell(executable_image_fp);
	fseek(executable_image_fp, 0, SEEK_SET);	
	if(verbose)
	{
		printf("Executable image length %d\n", executable_image_length);
	}	
	
	// read target executable image into stlink buffer
	fread(sl->q_buf, 1, executable_image_length, executable_image_fp);
	fclose(executable_image_fp);  
	
	// write the target executable image into target ram
	if(executable_image_length>Q_BUF_LEN)
	{
		fprintf(stderr, "Oops! ST-Link data transfer buffer is too small to hold target image.\n");
		goto on_error;
	}
    stlink_write_mem32(sl, RAM_START_ADDRESS, executable_image_length);
	if(verbose)
	{    
		printf("Executable image transferred.\n");
	}      
	
    // set target stack pointer and then set target pc register to
    // image entry address to cause executable image to run
    stlink_fwrite_finalize(sl, RAM_START_ADDRESS);
	if(verbose)
	{    
		printf("Target re-started for initialisation...");
	}      
    
    // wait for target executable image's init function to complete
	if(verbose)
	{    
		printf("complete\n");
	}      
    
    // halt target core
    stlink_force_debug(sl);
	if(verbose)
	{    
		printf("Target core halted.\n");
	}     
	
	// open and parse NOR flash image hex file
	hex_file_parse_result = stlink_parse_ihex(nor_filename, 
		NOR_ERASE_PATTERN, 
		&NOR_image_data, 
		&NOR_image_length, 
		&NOR_image_start);
	if (hex_file_parse_result == -1) 
	{
		fprintf(stderr, "Cannot parse %s as Intel-HEX file\n", nor_filename);
		goto on_error;
	}
	if(verbose)
	{    
		printf("NOR image file parsed.\n");	
	}
	
	// display estimated time
	printf("Estimated download time %ds\n", NOR_image_length / EST_DOWNLOAD_BYTES_PER_S);
	
	// if fill flag is set then overwrite image data with constant value
	if(fill)
	{
		memset(NOR_image_data, fill_byte, NOR_image_length);		
	}
	
	// if dump flag is set dump hex file contents to file in plain binary
	if(dump)
	{
		dump_file_fp=fopen(DUMP_FILENAME, "w");
		if(dump_file_fp==NULL)
		{
			if(verbose)
			{
				printf("Cannot open dump file\n");
			}
		}
		else
		{
			fwrite(NOR_image_data, 1, NOR_image_length, dump_file_fp);
			fclose(dump_file_fp);
		}
	}
	
	// calculate crc32 on nor flash image
	nor_flash_image_crc=crc32(0L, NOR_image_data, NOR_image_length);
	if(verbose)
	{
		printf("NOR flash image CRC32 is 0x%08X\n", nor_flash_image_crc);
	}
		
	// check that image start is in NOR flash
	if (NOR_image_start != NOR_FLASH_START_ADDRESS)
	{
		fprintf(stderr, "Hex file image start address is not the same as NOR flash start address\n");
		fprintf(stderr, "Hex file image start address=0x%X\n", NOR_image_start);
		fprintf(stderr, "NOR start start address=0x%X\n", NOR_FLASH_START_ADDRESS);
		goto on_error;		
	}
	
	// calculate blocks and bytes in last block
	NOR_blocks = NOR_image_length / NOR_FLASH_BLOCK_SIZE;
	NOR_remainder = NOR_image_length % NOR_FLASH_BLOCK_SIZE;	
	if(verbose)
	{    
		printf("NOR image length 0x%08X (%d)\n", NOR_image_length, NOR_image_length);
		printf("NOR image start address 0x%08X (%d)\n", NOR_image_start, NOR_image_start);
		printf("NOR whole blocks %d\n", NOR_blocks);
		printf("NOR bytes in last block %d\n", NOR_remainder);		
	} 	
	
	// program whole blocks into nor flash
	for(blocks=0; blocks<NOR_blocks; blocks++)
	{
		if(verbose)
		{
			if(fill)
			{
				printf("Filling 128k at address 0x%X with 0x%02X\n", NOR_FLASH_START_ADDRESS + blocks * NOR_FLASH_BLOCK_SIZE, fill_byte);				
			}
			else
			{
				printf("Sending 128k of data at address 0x%X\n", NOR_FLASH_START_ADDRESS + blocks * NOR_FLASH_BLOCK_SIZE);
			}
		}	
		// set up the values of the data structure theFlashParams in target ram
		write_flash_parameters(blocks, NOR_FLASH_BLOCK_SIZE, sl);	
		
		// send nor flash data to target transfer buffer in ram
		memset(sl->q_buf, 0xFF, VALUE_32K);
		memcpy(sl->q_buf, NOR_image_data + blocks * NOR_FLASH_BLOCK_SIZE, VALUE_32K);
		stlink_write_mem32(sl, RAM_BUFFER_AREA, VALUE_32K);	
		
		memset(sl->q_buf, 0xFF, VALUE_32K);
		memcpy(sl->q_buf, NOR_image_data + (blocks * NOR_FLASH_BLOCK_SIZE) + VALUE_32K, VALUE_32K);
		stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_32K, VALUE_32K);		
		
		memset(sl->q_buf, 0xFF, VALUE_32K);
		memcpy(sl->q_buf, NOR_image_data + (blocks * NOR_FLASH_BLOCK_SIZE) + VALUE_64K, VALUE_32K);
		stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_64K, VALUE_32K);		
		
		memset(sl->q_buf, 0xFF, VALUE_32K);
		memcpy(sl->q_buf, NOR_image_data + (blocks * NOR_FLASH_BLOCK_SIZE) + VALUE_96K, VALUE_32K);
		stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_96K, VALUE_32K);		
							
		// call FlashEraseWriteEntry function on target
		if(verbose)
		{
			printf("Target NOR erase/flash initiated on block %d of %d...", blocks, NOR_blocks);
		}

		stlink_write_reg(sl, FLASH_ERASE_WRITE_ENTRY_ADDRESS, ARM_PC_REGISTER);
		stlink_run(sl);

		// wait for flash erase and write on target
		stlink_wait_for_run_complete(sl);
		if(verbose)
		{
			printf("block %d done...", blocks);
		}
		else
		{
			printf("\r%d%%", blocks*100/NOR_blocks);
			fflush(stdout);
		}
		
		// halt target core
		stlink_force_debug(sl);
		if(verbose)
		{    
			printf("target core halted\n");
		}  		
	}
	
	// program remainder into final block
	if(verbose)
	{
		printf("Sending 128k of data at address 0x%X\n", NOR_FLASH_START_ADDRESS + blocks * NOR_FLASH_BLOCK_SIZE);
	}
	
	// set up the values of the data structure theFlashParams in target ram
	write_flash_parameters(blocks, NOR_FLASH_BLOCK_SIZE, sl);	
	
	// send nor flash data
	if(NOR_remainder <= VALUE_32K)
	{
		// part block
		memcpy(sl->q_buf, NOR_image_data + blocks * NOR_FLASH_BLOCK_SIZE, NOR_remainder);
		if(NOR_remainder % 4 > 0)
		{
			NOR_remainder += (4 - NOR_remainder % 4);
		}		
		stlink_write_mem32(sl, RAM_BUFFER_AREA, NOR_remainder);	
	}
	else
	{
		// 1st whole block
		memcpy(sl->q_buf, NOR_image_data + blocks * NOR_FLASH_BLOCK_SIZE, VALUE_32K);
		stlink_write_mem32(sl, RAM_BUFFER_AREA, VALUE_32K);	
		
		NOR_remainder -= VALUE_32K;
		
		if(NOR_remainder <= VALUE_32K)
		{
			// part block
			memcpy(sl->q_buf, NOR_image_data + blocks * NOR_FLASH_BLOCK_SIZE + VALUE_32K, NOR_remainder);
			if(NOR_remainder % 4 > 0)
			{
				NOR_remainder += (4 - NOR_remainder % 4);
			}
			stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_32K, NOR_remainder);				
		}
		else
		{
			// 2nd whole block
			memcpy(sl->q_buf, NOR_image_data + (blocks * NOR_FLASH_BLOCK_SIZE) + VALUE_32K, VALUE_32K);
			stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_32K, VALUE_32K);	
			
			NOR_remainder -= VALUE_32K;
				
			if(NOR_remainder <= VALUE_32K)
			{
				// part block		
				memcpy(sl->q_buf, NOR_image_data + blocks * NOR_FLASH_BLOCK_SIZE + VALUE_64K, NOR_remainder);
				if(NOR_remainder % 4 > 0)
				{
					NOR_remainder += (4 - NOR_remainder % 4);
				}				
				stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_64K, NOR_remainder);						
			}
			else
			{
				// 3rd whole block
				memcpy(sl->q_buf, NOR_image_data + (blocks * NOR_FLASH_BLOCK_SIZE) + VALUE_64K, VALUE_32K);
				stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_64K, VALUE_32K);		
				
				NOR_remainder -= VALUE_32K;

				// part block
				memcpy(sl->q_buf, NOR_image_data + blocks * NOR_FLASH_BLOCK_SIZE + VALUE_96K, NOR_remainder);
				if(NOR_remainder % 4 > 0)
				{
					NOR_remainder += (4 - NOR_remainder % 4);
				}				
				stlink_write_mem32(sl, RAM_BUFFER_AREA + VALUE_96K, NOR_remainder);			
			}
		}
	}
						
	// call FlashEraseWriteEntry function on target
	if(verbose)
	{
		printf("Calling NOR erase and flash on final block %d...", blocks);
	}
	else
	{
		printf("\r");
	}	
	stlink_write_reg(sl, FLASH_ERASE_WRITE_ENTRY_ADDRESS, ARM_PC_REGISTER);
	stlink_run(sl);  			
	// wait for flash erase and write on target
	stlink_wait_for_run_complete(sl);
	if(verbose)
	{
		printf("block %d done...", blocks);
	}
	
	// halt target core
	stlink_force_debug(sl);
	if(verbose)
	{    
		printf("target core halted\n");
	}  		
		
	// calculate CRC32 on target
	if(verbose)
	{
		printf("Calculating CRC on target\n", blocks);
	}
	
	// write parameters into theFlashParams for calling FlashChecksumEntry
	write_flash_parameters(0, NOR_image_length, sl);	

	// write start address of FlashChecksumEntry into target PC and call run
	stlink_write_reg(sl, FLASH_CHECKSUM_ENTRY_ADDRESS, ARM_PC_REGISTER);
	stlink_run(sl);  
	// wait for flash erase and write on target
	stlink_wait_for_run_complete(sl);

	// halt target core
	stlink_force_debug(sl);
	if(verbose)
	{    
		printf("Target core halted\n");
	}  	
	
	// read checksum from field .count of theFlashParams on target
	target_crc32_value = stlink_read_mem32(sl, THE_FLASH_PARAMS_ADDRESS + COUNT_OFFSET, 4);		
	memcpy(&target_crc32_value, sl->q_buf, 4); 
	if(verbose)
	{    
		printf("Target CRC32 0x%08X\n", target_crc32_value);
	}  
	
	// check local and target CRC's for equality
	if(nor_flash_image_crc == target_crc32_value)
	{
		if(verbose)
		{
			printf("Local and target CRC values equal\n");
		}
		if(fill)
		{
			printf("NOR filling with 0x%02X complete.\n", fill_byte);		
		}
		else
		{
			printf("NOR flashing complete.\n");
		}
	}
	else
	{
		printf("Local and target CRC values are unequal. ");
		if(fill)
		{
			printf("NOR filling with 0x%02X failed.\n", fill_byte);		
		}
		else
		{
			printf("NOR flashing failed.\n");
		}
		
		goto on_error;
	}		
        
    // close link to st-link/v2 device and clean up
	if(verbose)    
	{
		printf("Closing ST-Link/V2 connection and cleaning up\n");
	}
    free(NOR_image_data);
    stlink_close(sl);
    
    return 0;
    
on_error:
    free(NOR_image_data);
    stlink_exit_debug_mode(sl);
    stlink_close(sl);
	return -1;
}
