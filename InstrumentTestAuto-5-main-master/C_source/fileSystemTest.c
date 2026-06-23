/**
******************************************************************************
* @file fileSystemTes.c
* @author DEW
*
*
* @brief Test cases for test result module
******************************************************************************
*/

#include "tx_api.h"
#include "drvFs.h"
#include "fileUtilities.h"
#include "TextSerialiser.h"
#include "Console.h"
#include "drvCrc.h"
#include "halMsp.h"
#include "fileSystemTest.h"



STATIC eErrorCode FileTestReadWriteMinMax(uint32_t minSizeBytes, uint32_t maxSizeBytes);
STATIC eErrorCode  FileSystemTestHelper(const char* fileName);
STATIC void thread_1(ULONG value);
STATIC void thread_2(ULONG value);
STATIC void thread_T(ULONG value);

STATIC TIM_HandleTypeDef TimHandle;
STATIC TX_THREAD thread1;
STATIC TX_THREAD thread2;
STATIC TX_THREAD threadT;
STATIC volatile bool testFinished;
STATIC volatile bool thread1TestDone = false;
STATIC volatile bool thread2TestDone = false;
STATIC volatile uint32_t preemptionCounter = 0;
TX_MUTEX crcMutex;
TX_SEMAPHORE semaphoreThread1;
TX_SEMAPHORE semaphoreThread2;

void FileSystemTestInit(void)
{
  /* Enable TIM2 clock */
  __HAL_RCC_TIM2_CLK_ENABLE();

  /* Initialize TIM2 */
  TimHandle.Instance = TIM2;

  /* Initialize TIM2 peripheral as follows to run at 100Mhz:
   * Period = n/a
   * Prescaler = 0
   * ClockDivision = 0
   * Counter direction = Down
   */
  TimHandle.Init.Period = 0u;
  TimHandle.Init.Prescaler = 0;
  TimHandle.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
  TimHandle.Init.CounterMode = TIM_COUNTERMODE_DOWN;
  TimHandle.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;

  HAL_TIM_Base_Init( &TimHandle );
  
  HAL_NVIC_SetPriority(TIM2_IRQn, 1, 1 );
  HAL_NVIC_EnableIRQ(TIM2_IRQn);
  
  static ULONG thread1Stack[ (1024*8) / sizeof(ULONG) ];
  if (TX_SUCCESS != tx_thread_create(&thread1,
                                     "Thread 1",
                                     thread_1,
                                     0,
                                     thread1Stack,
                                     sizeof(thread1Stack),
                                     2,
                                     2,
                                     TX_NO_TIME_SLICE,
                                     TX_AUTO_START)
    )
  {
    CRITICAL_LOG("Thread 1 Creation Failed");
  }
  
  static ULONG   thread2Stack[ (1024*8) / sizeof(ULONG) ];
  if (TX_SUCCESS != tx_thread_create(&thread2,
                                     "Thread 2",
                                     thread_2,
                                     0,
                                     thread2Stack,
                                     sizeof(thread2Stack),
                                     1,
                                     1,
                                     TX_NO_TIME_SLICE,
                                     TX_AUTO_START)
    )
  {
    CRITICAL_LOG("Thread 2 Creation Failed");
  }

  static ULONG   threadTestStack[ (1024*8) / sizeof(ULONG) ];
  if (TX_SUCCESS != tx_thread_create(&threadT,
                                     "Thread Test",
                                     thread_T,
                                     0,
                                     threadTestStack,
                                     sizeof(threadTestStack),
                                     3,
                                     3,
                                     TX_NO_TIME_SLICE,
                                     TX_AUTO_START)
    )
  {
    CRITICAL_LOG("Thread Test Creation Failed");
  }
  
  if (TX_SUCCESS != tx_mutex_create( &crcMutex, (CHAR *)"CRC Mutex", TX_INHERIT ))
  {
    CRITICAL_LOG("CRC Mutex Creation Failed");
  }

  if (TX_SUCCESS != tx_semaphore_create(&semaphoreThread1, (CHAR *)"Thread 1 Semaphore", 0) )
  {
    CRITICAL_LOG("Thread 1 Semaphore Creation Failed");
  }

  if (TX_SUCCESS != tx_semaphore_create(&semaphoreThread2, (CHAR *)"Thread 2 Semaphore", 0) )
  {
    CRITICAL_LOG("Thread 1 Semaphore Creation Failed");
  }
}

void TIM2_IRQHandler(void)
{
  /* clear interrupt request flag */
  TimHandle.Instance->SR &= ~TIM_IT_UPDATE;
  
  ASSERT(TX_SUCCESS == tx_semaphore_put(&semaphoreThread2));
}

STATIC void thread_1(ULONG value)
{
  while (true)
  {
    /* suspend */
    preemptionCounter = 0;

    ASSERT(TX_SUCCESS == tx_semaphore_get(&semaphoreThread1, TX_WAIT_FOREVER));
  
    HAL_LED1_ON
      
    /* do stuff ... */
      eErrorCode eCode = FileTestReadWriteMinMax(0, 0); // params not currently used
      if (OK_STATUS != eCode)
      {
        CRITICAL_LOG("THREAD 1: File test failed error %d", eCode);
      }
    
    HAL_LED1_OFF
    
    if (0 == preemptionCounter)
    {
      testFinished = true;
    }
    
    thread1TestDone = true;    
  }
}

STATIC void thread_2(ULONG value)
{
  while (true)
  {
    /* suspend until ready to run */
    ASSERT(TX_SUCCESS == tx_semaphore_get(&semaphoreThread2, TX_WAIT_FOREVER));
  
    HAL_LED2_ON
    
    // increment a counter to check for pre-emption of thread 1
    preemptionCounter++;
     
    /* do stuff ... */
      
      /* disrupt file operations */
//      uint32_t start = HAL_GetTick();
//      while (HAL_GetTick() - start < 50);
    
    
      eErrorCode eCode = FileTestReadWriteMinMax(0, 0); // params not currently used
      if (OK_STATUS != eCode)
      {
        CRITICAL_LOG("THREAD 1: File test failed error %d", eCode);
      }
    
    HAL_LED2_OFF

    thread2TestDone = true;
  }  
}

STATIC void delay0Nops(void)
{
}

STATIC void delay1Nops(void)
{
  __asm("NOP"); // 1 extra instruction delay
}

void (*delayFns[2])(void) = {
  delay1Nops,
  delay0Nops
};


STATIC void thread_T(ULONG value)
{  
  /* enable the timer in one shot mode */    
  TimHandle.Instance->CR1 |= (TIM_CR1_OPM | TIM_CR1_URS);

  /* ensure irq status flag is cleared */
  TimHandle.Instance->SR &= ~TIM_IT_UPDATE;
  
  /* enable underflow/overflow interrupts */
  TimHandle.Instance->DIER |= TIM_DIER_UIE;

  testFinished = false;

  CRITICAL_LOG("Starting file system concurrency test");    
  
  for (uint32_t offset = 0; offset < 10000; offset++)
  {
    
    /* delay is in CPU clock ticks (i.e. 200MHz */
    uint32_t delay = 1 + offset; //start from at least one timer tick
    
    do
    {
      HAL_LED3_ON

      /* load delay counter into TIM2 counter register */
      __HAL_TIM_SET_AUTORELOAD( &TimHandle, delay);

      /* start the timer decrementing */
      TimHandle.Instance->CR1 |= TIM_CR1_CEN;

      /* alternately delay by 1 nop to give instruction level accuracy */
//      delayFns[delay & 1]();  
      
      /* run thread 1 which will be pre-empted by thread 2 */
      ASSERT(TX_SUCCESS == tx_semaphore_put(&semaphoreThread1));

      /* block until the test threads have completed */
      while (!thread1TestDone || !thread2TestDone);
      
      thread1TestDone = false;
      thread2TestDone = false;
      
      HAL_LED3_OFF;

      uint32_t start = HAL_GetTick();
      while (HAL_GetTick() - start < 2);
      
      delay += 10000;
    } while (!testFinished);
    
    testFinished = false;
    
    CRITICAL_LOG("Test pass %d of 10000 complete", offset + 1);    
  }
  
}


/**
* @brief  Test case to multiply check files
* print its contents
*/
void  FileSystemTestFunction(const FileTestParams_t*  pFileTestParams)
{
  eErrorCode eCode = OK_STATUS;
  uint32_t i;

  switch (pFileTestParams->fileTestType)
  {
    case 1:
      // make enum
      for (i = 0; (i < pFileTestParams->numberOfIterations) && (eCode == OK_STATUS); i++)
      {
        eCode = FileTestReadWriteMinMax(pFileTestParams->fileSizeMinBytes, 
          pFileTestParams->fileSizeMaxBytes);
      }
      break;

    default:
      eCode = ERROR_BAD_ARGS;
      break;
  }

  if (OK_STATUS == eCode)
  {
    CRITICAL_LOG("FileSystemTest OK, %u files written and read",
      pFileTestParams->numberOfIterations);
  }

  ERROR_CHECK(eCode);
}

// min max unused yet
STATIC eErrorCode FileTestReadWriteMinMax(uint32_t minSizeBytes, uint32_t maxSizeBytes)
{
  eErrorCode eCode;
  char fileName[50];
  static uint32_t fileNum = 0;


  // Enter Critical Section
  ASSERT(TX_SUCCESS == tx_mutex_get( &crcMutex, TX_WAIT_FOREVER ));
    
    (void)snprintf(fileName, 50, "TF%06u.BIN", fileNum);
    fileNum++;

  ASSERT(TX_SUCCESS == tx_mutex_put( &crcMutex ));
  // Exit Critical Section
  
  eCode = FileSystemTestHelper(fileName);
 
  ERROR_CHECK(eCode);
  return eCode;
}





/**
* @brief  Test case to open a file, write to it and close. Then crc it and check against 
* written data. todo make elegant (w/o big buffer)
*/
STATIC eErrorCode  FileSystemTestHelper(const char* fileName)
{
  FSFile_t fsFile;
 
  Crc32Context_t ctx;
  uint32_t numRead = 0;
  uint32_t numWritten = 0;
  eErrorCode eCode = ERROR_UNDEFINED;
  FSMedia_t* pDisk = DrvFs_GetMediaSdMMC();
  uint8_t testBuffer[4096];
  uint32_t crc32Written = 0;
  uint32_t crc32Readback = 0xFFFFFFFF;
    
  for (uint32_t i = 0; i < sizeof(testBuffer); i++)
  {
    testBuffer[i] = rand();
  }

  // Enter Critical Section    
  ASSERT(TX_SUCCESS == tx_mutex_get( &crcMutex, TX_WAIT_FOREVER ));

    // CRC of data to be written...
    (void)DrvCrc_CalcCrc32Init(&ctx, CRC32_INITIAL_VALUE);

    // call this once or multiple times on data (eg as chunks come in)
    DrvCrc_CalcCrc32Accumulate(&ctx,
      testBuffer,
      sizeof(testBuffer));
   
    crc32Written = DrvCrc_CalcCrc32Finish(&ctx);

  ASSERT(TX_SUCCESS == tx_mutex_put( &crcMutex ));
  // Exit Critical Section    

 
  
  const FSOpenParams_t openParams1 = { .permission = FS_OPEN_WRITECREATE,
                                       .pMedia = pDisk };
  
  eCode = DrvFS_Open(fileName, &openParams1, &fsFile);
  
  if (OK_STATUS == eCode)
  {
    eCode = DrvFS_Write(&fsFile, testBuffer, sizeof(testBuffer));
    
    if (OK_STATUS == eCode)
    {
      eCode = DrvFS_Close(&fsFile);
      numWritten = sizeof(testBuffer);
    }
  }
  else
  {
    CRITICAL_LOG("Failed to open file for writing");
  }

  
  //
  // clear the test buffer
  //
  memset(testBuffer, 0, sizeof(testBuffer));

  
  if (OK_STATUS == eCode)
  {
    const FSOpenParams_t openParams2 = { .permission = FS_OPEN_READONLY,
                                         .pMedia = pDisk };

    //
    // Open to do a readback
    //
        
    eCode = DrvFS_Open(fileName, &openParams2, &fsFile);
  
    if (OK_STATUS == eCode)
    {
      eCode = DrvFS_Read(&fsFile, testBuffer, sizeof(testBuffer), &numRead);
      
      if (OK_STATUS == eCode)
      {
        eCode = DrvFS_Close(&fsFile);
      }
    }
    else
    {
      CRITICAL_LOG("Failed to open file for reading");
    }
    
    // Enter Critical Section    
    ASSERT(TX_SUCCESS == tx_mutex_get( &crcMutex, TX_WAIT_FOREVER ));
    
      // CRC of data to be written...
      (void)DrvCrc_CalcCrc32Init(&ctx, CRC32_INITIAL_VALUE);

      // call this once or multiple times on data (eg as chunks come in)
      DrvCrc_CalcCrc32Accumulate(&ctx,
        testBuffer,
        sizeof(testBuffer));
     
      crc32Readback = DrvCrc_CalcCrc32Finish(&ctx);
      
    ASSERT(TX_SUCCESS == tx_mutex_put( &crcMutex ));
    // Exit Critical Section    


    //
    // Check the CRCs match for the written and readback data
    //
    if ( (crc32Written != crc32Readback) || (numRead != numWritten) )
    {
      // crc fail
      eCode = ERROR_UNDEFINED;
    }
      
  }
  else
  {
    CRITICAL_LOG("Failed to save a file %d\n", eCode);
  }

  if (OK_STATUS == eCode)
  {
    // OK, so delete test file
    eCode = DrvFS_Delete(pDisk, fileName);
  }

  return eCode;
}

 
/**
* @}
*/


/********************************** End Of File ******************************/
