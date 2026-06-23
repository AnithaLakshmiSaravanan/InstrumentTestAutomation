from __future__ import absolute_import
import re

from parameterized import parameterized
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING, BaseTestImmuno
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP, REGEXP_TIMESTAMP

TEST_TYPES = {  # Match test type number to test type in base_test_general.py _select_sample_type()
    2: 'INR',
    3: 'D-Dimer',
    4: 'CRP',
    5: 'HbA1c',
    19: 'covidanti',  # 19 is SARS-CoV-2 Ag Ultra
    14: 'fluvidcustom'  # 14 is SARS-CoV-2 & FluA/B
}

#region expected_results
CRP_QC_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=2301,
SampleType=1 LIQUID_CONTROL
nTestTypeNumber=4,
TimeOfTest: Wed Mar 26 10:21:27 2025
------
PATIENT
------
surname=""
forename=""
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000
patientSearchId=0,
------
REQUESTOR
------
testOrderId=0,
name="",
requestorGuid = 00000000-0000-0000-0000-000000000000
referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002
------
INSTRUMENT
------
serialNumber=1998843323,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=1234567,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Dec 31 00:00:00 2030
totalNumberOfMeasurements=7,
testErrorCode=0,
fQCOverall=0,
testPurpose = 1 : TEST_PURPOSE_QC
controlLiquidLotNumber=9876543,
controlLevelNumber=2,
controlLevelName="Level 2",
qualityControlNumber="1009-8765-4300-0162",
------
RESULT 0 (OK_STATUS)
  Name  = Hct
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 0.252824
  Std.  = 0,3 %
  Ind.  = 0,3 %
------
readingNumber=1,
nAssayNumber=6,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=0.252824,
IndicatedQuantitativeResultInIndicatedUnits=0.252824,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=100.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=0.252824,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Hct",
qualitativeResultText="",
quantitativeStandardValueText="0,3",
quantitativeStandardUnitsText="%",
indicatedValueText="0,3",
indicatedUnitsText="%",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = CRP Sens-1
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 36.000004
  Std.  = 36,0 mg/L
  Ind.  = 36,0 mg/L
------
readingNumber=2,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=36.000004,
IndicatedQuantitativeResultInIndicatedUnits=36.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=36.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP Sens-1",
qualitativeResultText="",
quantitativeStandardValueText="36,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="36,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 2 (OK_STATUS)
  Name  = CRP Sens-2
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 34.000004
  Std.  = 34,0 mg/L
  Ind.  = 34,0 mg/L
------
readingNumber=3,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=34.000004,
IndicatedQuantitativeResultInIndicatedUnits=34.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=34.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP Sens-2",
qualitativeResultText="",
quantitativeStandardValueText="34,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="34,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 3 (OK_STATUS)
  Name  = CRP Range
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 50.000004
  Std.  = 50,0 mg/L
  Ind.  = 50,0 mg/L
------
readingNumber=4,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=50.000004,
IndicatedQuantitativeResultInIndicatedUnits=50.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=50.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP Range",
qualitativeResultText="",
quantitativeStandardValueText="50,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="50,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 4 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 5000.000000
  Std.  = 5000 
  Ind.  = Valid 
------
readingNumber=5,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=5000.000000,
IndicatedQuantitativeResultInIndicatedUnits=5000.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5000.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="5000",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
RESULT 5 (OK_STATUS)
  Name  = CRP
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 35.000004
  Std.  = 35,0 mg/L
  Ind.  = 35,0 mg/L
------
readingNumber=6,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=6,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=35.000004,
IndicatedQuantitativeResultInIndicatedUnits=35.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=250.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=35.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=125.000000,
assayName="CRP",
qualitativeResultText="",
quantitativeStandardValueText="35,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="35,0",
indicatedUnitsText="mg/L",
normalQcUpperText="250,0",
normalQcLowerText="0,0",
qcTargetText="125",

------
RESULT 6 (OK_STATUS)
  Name  = CRP SensAve
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 35.000004
  Std.  = 35,0 mg/L
  Ind.  = 35,0 mg/L
------
readingNumber=7,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=35.000004,
IndicatedQuantitativeResultInIndicatedUnits=35.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=35.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP SensAve",
qualitativeResultText="",
quantitativeStandardValueText="35,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="35,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

CRP_PT_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=1927,
SampleType=8192 PLASMA
nTestTypeNumber=4,
TimeOfTest: Wed Mar 26 09:11:02 2025
------
PATIENT
------
surname="McBoatface"
forename="Boaty"
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000
patientSearchId=342,
------
REQUESTOR
------
testOrderId=0,
name="",
requestorGuid = 00000000-0000-0000-0000-000000000000
referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002
------
INSTRUMENT
------
serialNumber=1998843424,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=1234567,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Dec 31 00:00:00 2030
totalNumberOfMeasurements=7,
testErrorCode=0,
fQCOverall=0,
testPurpose = 0 : TEST_PURPOSE_PATIENT_TEST
controlLiquidLotNumber=0,
controlLevelNumber=0,
controlLevelName="",
qualityControlNumber="",
------
RESULT 0 (OK_STATUS)
  Name  = Hct
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 0.252824
  Std.  = 0,3 %
  Ind.  = 0,3 %
------
readingNumber=1,
nAssayNumber=6,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=0.252824,
IndicatedQuantitativeResultInIndicatedUnits=0.252824,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=100.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=0.252824,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Hct",
qualitativeResultText="",
quantitativeStandardValueText="0,3",
quantitativeStandardUnitsText="%",
indicatedValueText="0,3",
indicatedUnitsText="%",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = CRP Sens-1
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 36.000004
  Std.  = 36,0 mg/L
  Ind.  = 36,0 mg/L
------
readingNumber=2,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=36.000004,
IndicatedQuantitativeResultInIndicatedUnits=36.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=36.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP Sens-1",
qualitativeResultText="",
quantitativeStandardValueText="36,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="36,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 2 (OK_STATUS)
  Name  = CRP Sens-2
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 34.000004
  Std.  = 34,0 mg/L
  Ind.  = 34,0 mg/L
------
readingNumber=3,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=34.000004,
IndicatedQuantitativeResultInIndicatedUnits=34.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=34.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP Sens-2",
qualitativeResultText="",
quantitativeStandardValueText="34,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="34,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 3 (OK_STATUS)
  Name  = CRP Range
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 50.000004
  Std.  = 50,0 mg/L
  Ind.  = 50,0 mg/L
------
readingNumber=4,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=50.000004,
IndicatedQuantitativeResultInIndicatedUnits=50.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=50.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP Range",
qualitativeResultText="",
quantitativeStandardValueText="50,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="50,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 4 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 5000.000000
  Std.  = 5000 
  Ind.  = Valid 
------
readingNumber=5,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=5000.000000,
IndicatedQuantitativeResultInIndicatedUnits=5000.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5000.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="5000",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
RESULT 5 (OK_STATUS)
  Name  = CRP
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 35.000004
  Std.  = 35,0 mg/L
  Ind.  = 35,0 mg/L
------
readingNumber=6,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=6,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=35.000004,
IndicatedQuantitativeResultInIndicatedUnits=35.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=35.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP",
qualitativeResultText="",
quantitativeStandardValueText="35,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="35,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
RESULT 6 (OK_STATUS)
  Name  = CRP SensAve
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 35.000004
  Std.  = 35,0 mg/L
  Ind.  = 35,0 mg/L
------
readingNumber=7,
nAssayNumber=4,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=35.000004,
IndicatedQuantitativeResultInIndicatedUnits=35.000004,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=250.000000,
AnalyticalRangeLowerLimit=5.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=35.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="CRP SensAve",
qualitativeResultText="",
quantitativeStandardValueText="35,0",
quantitativeStandardUnitsText="mg/L",
indicatedValueText="35,0",
indicatedUnitsText="mg/L",
normalQcUpperText="0,0",
normalQcLowerText="0,0",
qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

HBA1C_QC_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=34082,
SampleType=1 LIQUID_CONTROL

nTestTypeNumber=5,
TimeOfTest: Tue Jan 14 12:20:17 2025

------
PATIENT
------
surname=""
forename=""
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000

patientSearchId=0,
------
REQUESTOR
------
testOrderId=0,
name="",

requestorGuid = 00000000-0000-0000-0000-000000000000

referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002

------
INSTRUMENT
------
serialNumber=1986710528,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=1000005,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Sep 23 00:00:00 2031

totalNumberOfMeasurements=6,
testErrorCode=0,
fQCOverall=0,

testPurpose = 1 : TEST_PURPOSE_QC
controlLiquidLotNumber=777,
controlLevelNumber=2,
controlLevelName="Level 2",
qualityControlNumber="2025-0010-1017-7783",
------
RESULT 0 (OK_STATUS)
  Name  = Haemoglobin
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 0.000506
  Std.  = 0,00 g/L
  Ind.  = 0,00 g/L
------
readingNumber=1,
nAssayNumber=6,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,

QuantitativeResultAsReadInStandardUnits=0.000506,
IndicatedQuantitativeResultInIndicatedUnits=0.000506,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=100.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=0.252824,

IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Haemoglobin",
qualitativeResultText="",
quantitativeStandardValueText="0,00",
quantitativeStandardUnitsText="g/L",
indicatedValueText="0,00",
indicatedUnitsText="g/L",
normalQcUpperText="0,00",
normalQcLowerText="0,00",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = Ch1
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5 mmol/mol
  Ind.  = 5 mmol/mol
------

readingNumber=2,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=150.000000,
AnalyticalRangeLowerLimit=0.000000,

NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Ch1",
qualitativeResultText="",
quantitativeStandardValueText="5",
quantitativeStandardUnitsText="mmol/mol",
indicatedValueText="5",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0",
normalQcLowerText="0",
qcTargetText="",


------
RESULT 2 (OK_STATUS)
  Name  = Ch2
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5 mmol/mol
  Ind.  = 5 mmol/mol
------
readingNumber=3,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,

ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=150.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Ch2",
qualitativeResultText="",
quantitativeStandardValueText="5",

quantitativeStandardUnitsText="mmol/mol",
indicatedValueText="5",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0",
normalQcLowerText="0",
qcTargetText="",

------
RESULT 3 (OK_STATUS)
  Name  = ch3
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5 mmol/mol
  Ind.  = 5 mmol/mol
------
readingNumber=4,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,

QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=150.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,

RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="ch3",
qualitativeResultText="",
quantitativeStandardValueText="5",
quantitativeStandardUnitsText="mmol/mol",
indicatedValueText="5",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0",
normalQcLowerText="0",
qcTargetText="",

------
RESULT 4 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 5.100000
  Std.  = 5 
  Ind.  = Valid 
------
readingNumber=5,

nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=5,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,

NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="5",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------

RESULT 5 (OK_STATUS)
  Name  = HbA1c
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5,1 %
  Ind.  = 5,10 mmol/mol
------
readingNumber=6,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=6,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,

ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=14.000000,
AnalyticalRangeLowerLimit=4.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=8.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=2.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=5.000000,
assayName="HbA1c",
qualitativeResultText="",
quantitativeStandardValueText="5,1",

quantitativeStandardUnitsText="%",
indicatedValueText="5,10",
indicatedUnitsText="mmol/mol",
normalQcUpperText="8,00",
normalQcLowerText="2,00",
qcTargetText="5,00",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

HBA1C_PT_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=66341,
SampleType=64 FINGERSTICK_BLOOD

nTestTypeNumber=5,
TimeOfTest: Wed Jan 15 14:02:54 2025

------
PATIENT
------
surname="Bonham-Carter"
forename="-=(#)%,?!'/+<>@.~8Wq"
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000

patientSearchId=1426,
------
REQUESTOR

------
testOrderId=0,
name="",
requestorGuid = 00000000-0000-0000-0000-000000000000

referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002

------
INSTRUMENT
------
serialNumber=1986811467,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=1000005,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Sep 23 00:00:00 2031

totalNumberOfMeasurements=6,

testErrorCode=0,
fQCOverall=0,
testPurpose = 0 : TEST_PURPOSE_PATIENT_TEST
controlLiquidLotNumber=0,
controlLevelNumber=0,
controlLevelName="",
qualityControlNumber="",
------
RESULT 0 (OK_STATUS)
  Name  = Haemoglobin
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 8.000000
  Std.  = 8,00 g/L
  Ind.  = 8,00 g/L
------
readingNumber=1,
nAssayNumber=6,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,

eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=8.000000,
IndicatedQuantitativeResultInIndicatedUnits=8.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=100.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,

RawSignalValue=0.252824,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Haemoglobin",
qualitativeResultText="",
quantitativeStandardValueText="8,00",
quantitativeStandardUnitsText="g/L",
indicatedValueText="8,00",
indicatedUnitsText="g/L",
normalQcUpperText="0,00",
normalQcLowerText="0,00",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = Ch1
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5 mmol/mol
  Ind.  = 5 mmol/mol
------
readingNumber=2,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=150.000000,
AnalyticalRangeLowerLimit=0.000000,

NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Ch1",
qualitativeResultText="",
quantitativeStandardValueText="5",
quantitativeStandardUnitsText="mmol/mol",
indicatedValueText="5",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0",

normalQcLowerText="0",
qcTargetText="",

------
RESULT 2 (OK_STATUS)
  Name  = Ch2
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5 mmol/mol
  Ind.  = 5 mmol/mol
------
readingNumber=3,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,

ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=150.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Ch2",
qualitativeResultText="",

quantitativeStandardValueText="5",
quantitativeStandardUnitsText="mmol/mol",
indicatedValueText="5",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0",
normalQcLowerText="0",
qcTargetText="",

------
RESULT 3 (OK_STATUS)
  Name  = ch3
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.100000
  Std.  = 5 mmol/mol
  Ind.  = 5 mmol/mol
------
readingNumber=4,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,

eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=150.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,

NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="ch3",
qualitativeResultText="",
quantitativeStandardValueText="5",
quantitativeStandardUnitsText="mmol/mol",
indicatedValueText="5",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0",
normalQcLowerText="0",
qcTargetText="",

------
RESULT 4 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 5.100000
  Std.  = 5 
  Ind.  = Valid 
------
readingNumber=5,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=5,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=5.100000,
IndicatedQuantitativeResultInIndicatedUnits=5.100000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,

NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="5",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",

qcTargetText="",

------

RESULT 5 (OK_STATUS)
  Name  = HbA1c
  Type  = ASSAY_SIGNAL_TYPE_QUANTITATIVE
  Raw   = 5.264628
  Std.  = 5,3 %
  Ind.  = 5,26 mmol/mol
------
readingNumber=6,
nAssayNumber=5,
eAssayFunction=2,
eDisplayPosition=6,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=0,
QuantitativeResultAsReadInStandardUnits=5.264628,
IndicatedQuantitativeResultInIndicatedUnits=5.260000,

ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=14.000000,
AnalyticalRangeLowerLimit=4.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5.100000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="HbA1c",
qualitativeResultText="",

quantitativeStandardValueText="5,3",
quantitativeStandardUnitsText="%",
indicatedValueText="5,26",
indicatedUnitsText="mmol/mol",
normalQcUpperText="0,00",
normalQcLowerText="0,00",
qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

ULTRA_QC_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=73356,
SampleType=1 LIQUID_CONTROL

nTestTypeNumber=19,
TimeOfTest: Tue Feb  4 08:32:30 2025

------
PATIENT
------
surname=""
forename=""
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000

patientSearchId=0,
------
REQUESTOR
------
testOrderId=0,
name="",

requestorGuid = 00000000-0000-0000-0000-000000000000

referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002

------
INSTRUMENT
------
serialNumber=1986811467,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=7777777,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Jan  1 00:00:00 2030

totalNumberOfMeasurements=2,
testErrorCode=0,
fQCOverall=0,

testPurpose = 1 : TEST_PURPOSE_QC
controlLiquidLotNumber=8888888,
controlLevelNumber=2,
controlLevelName="Negative",
qualityControlNumber="1008-8888-8800-0122",
------
RESULT 0 (OK_STATUS)
  Name  = SARS-CoV-2 Ag
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 20000.000000
  Std.  = 20000 
  Ind.  = POSITIVE + 
------
readingNumber=1,
nAssayNumber=16,
eAssayFunction=1,
eDisplayPosition=1,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,

QuantitativeResultAsReadInStandardUnits=20000.000000,
IndicatedQuantitativeResultInIndicatedUnits=20000.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,

RawSignalValue=1.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="SARS-CoV-2 Ag",
qualitativeResultText="POSITIVE +",
quantitativeStandardValueText="20000",
quantitativeStandardUnitsText="",
indicatedValueText="POSITIVE +",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 3000.000000
  Std.  = 3000 

  Ind.  = Valid 
------
readingNumber=2,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=3000.000000,
IndicatedQuantitativeResultInIndicatedUnits=3000.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,

NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=3000.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="3000",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",

normalQcLowerText="",
qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

ULTRA_PT_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=73357,
SampleType=1024 NASAL_SWAB

nTestTypeNumber=19,
TimeOfTest: Tue Feb  4 08:32:58 2025

------
PATIENT
------
surname="1234567890ABCdefGHIk"
forename="Kelly-Anne"
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000

patientSearchId=1465,
------
REQUESTOR
------
testOrderId=0,
name="",

requestorGuid = 00000000-0000-0000-0000-000000000000

referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002

------
INSTRUMENT
------
serialNumber=1986811467,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=7777777,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Jan  1 00:00:00 2030

totalNumberOfMeasurements=2,
testErrorCode=0,
fQCOverall=0,

testPurpose = 0 : TEST_PURPOSE_PATIENT_TEST
controlLiquidLotNumber=0,
controlLevelNumber=0,
controlLevelName="",
qualityControlNumber="",
------
RESULT 0 (OK_STATUS)
  Name  = SARS-CoV-2 Ag
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 20000.000000
  Std.  = 20000 
  Ind.  = POSITIVE + 
------
readingNumber=1,
nAssayNumber=16,
eAssayFunction=1,
eDisplayPosition=1,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,

QuantitativeResultAsReadInStandardUnits=20000.000000,
IndicatedQuantitativeResultInIndicatedUnits=20000.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,

RawSignalValue=1.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="SARS-CoV-2 Ag",
qualitativeResultText="POSITIVE +",
quantitativeStandardValueText="20000",
quantitativeStandardUnitsText="",
indicatedValueText="POSITIVE +",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 3000.000000
  Std.  = 3000 
  Ind.  = Valid 
------

readingNumber=2,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=3000.000000,
IndicatedQuantitativeResultInIndicatedUnits=3000.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,

NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=3000.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="3000",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",

qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

FLUVID_QC_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=73358,
SampleType=1 LIQUID_CONTROL

nTestTypeNumber=14,
TimeOfTest: Tue Feb  4 08:34:33 2025

------
PATIENT
------
surname=""
forename=""
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000

patientSearchId=0,
------
REQUESTOR
------
testOrderId=0,
name="",

requestorGuid = 00000000-0000-0000-0000-000000000000

referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002

------
INSTRUMENT
------
serialNumber=1986811467,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=5000710,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Dec 31 00:00:00 2030

totalNumberOfMeasurements=4,
testErrorCode=0,
fQCOverall=1,

testPurpose = 1 : TEST_PURPOSE_QC
controlLiquidLotNumber=9999999,
controlLevelNumber=2,
controlLevelName="Negative",
qualityControlNumber="1009-9999-9900-0142",
------
RESULT 0 (OK_STATUS)
  Name  = SARS-CoV-2 Ag
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 5300.000000
  Std.  = 5000 
  Ind.  = POSITIVE + 
------
readingNumber=1,
nAssayNumber=16,
eAssayFunction=1,
eDisplayPosition=1,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,

QuantitativeResultAsReadInStandardUnits=5300.000000,
IndicatedQuantitativeResultInIndicatedUnits=5300.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=914.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,

RawSignalValue=5300.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=1,
qcTargetValue=457.000000,
assayName="SARS-CoV-2 Ag",
qualitativeResultText="POSITIVE +",
quantitativeStandardValueText="5000",
quantitativeStandardUnitsText="",
indicatedValueText="POSITIVE +",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="500",

------
RESULT 1 (OK_STATUS)
  Name  = Flu A
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 200.000000
  Std.  = 200 

  Ind.  = NEGATIVE - 
------
readingNumber=2,
nAssayNumber=7,
eAssayFunction=1,
eDisplayPosition=2,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=200.000000,
IndicatedQuantitativeResultInIndicatedUnits=200.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,

NormalRangeUpperLimitOrQCUpperLimitRange=2514.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=200.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=1257.000000,
assayName="Flu A",
qualitativeResultText="NEGATIVE -",
quantitativeStandardValueText="200",
quantitativeStandardUnitsText="",
indicatedValueText="NEGATIVE -",
indicatedUnitsText="",

normalQcUpperText="",
normalQcLowerText="",
qcTargetText="1000",

------
RESULT 2 (OK_STATUS)
  Name  = Flu B
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 100.000000
  Std.  = 100 
  Ind.  = NEGATIVE - 
------
readingNumber=3,
nAssayNumber=8,
eAssayFunction=1,
eDisplayPosition=3,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=100.000000,
IndicatedQuantitativeResultInIndicatedUnits=100.000000,

ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=2831.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=100.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=1415.500000,

assayName="Flu B",
qualitativeResultText="NEGATIVE -",
quantitativeStandardValueText="100",
quantitativeStandardUnitsText="",
indicatedValueText="NEGATIVE -",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="1000",

------
RESULT 3 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 500.000000
  Std.  = 500 
  Ind.  = Valid 
------
readingNumber=4,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,

bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=500.000000,
IndicatedQuantitativeResultInIndicatedUnits=500.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,

NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=500.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="500",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,

qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,
-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""

FLUVID_PT_RESULT = """-----------------------------------------------------------
TEST RESULT STRUCT
-----------------------------------------------------------
testSequenceNumber=73359,
SampleType=1024 NASAL_SWAB

nTestTypeNumber=14,
TimeOfTest: Tue Feb  4 08:35:08 2025

------
PATIENT
------
surname="Fry"
forename="12345<LmNoP>qRs0.z3V"
dob(dd-mm-yyyy): 0-0-0
gender: N/A
patientGuid = 00000000-0000-0000-0000-000000000000

patientSearchId=1466,
------
REQUESTOR
------
testOrderId=0,
name="",

requestorGuid = 00000000-0000-0000-0000-000000000000

referenceTestOrderId="",
------
USER
------
name="Administrator"

UserOperatorGuid = 00000000-0000-0000-0000-000000000002

------
INSTRUMENT
------
serialNumber=1986811467,
nInstrumentCalibrationResult=0,
instrumentCalibrationStatus=0,
------
MEASUREMENTS
------
testDeviceLotNumber=5000710,
testDeviceSequenceNumber=100001,
ExpiryTime: Tue Dec 31 00:00:00 2030

totalNumberOfMeasurements=4,
testErrorCode=0,
fQCOverall=0,
testPurpose = 0 : TEST_PURPOSE_PATIENT_TEST

controlLiquidLotNumber=0,
controlLevelNumber=0,
controlLevelName="",
qualityControlNumber="",
------
RESULT 0 (OK_STATUS)
  Name  = SARS-CoV-2 Ag
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 5300.000000
  Std.  = 5000 
  Ind.  = POSITIVE + 
------
readingNumber=1,
nAssayNumber=16,
eAssayFunction=1,
eDisplayPosition=1,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=5300.000000,

IndicatedQuantitativeResultInIndicatedUnits=5300.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=5300.000000,
IntegrationTimeUsed=0,

ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="SARS-CoV-2 Ag",
qualitativeResultText="POSITIVE +",
quantitativeStandardValueText="5000",
quantitativeStandardUnitsText="",
indicatedValueText="POSITIVE +",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
RESULT 1 (OK_STATUS)
  Name  = Flu A
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 200.000000
  Std.  = 200 
  Ind.  = NEGATIVE - 
------
readingNumber=2,
nAssayNumber=7,

eAssayFunction=1,
eDisplayPosition=2,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=200.000000,
IndicatedQuantitativeResultInIndicatedUnits=200.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,

NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=200.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Flu A",
qualitativeResultText="NEGATIVE -",
quantitativeStandardValueText="200",
quantitativeStandardUnitsText="",
indicatedValueText="NEGATIVE -",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------

RESULT 2 (OK_STATUS)
  Name  = Flu B
  Type  = ASSAY_SIGNAL_TYPE_QUALITATIVE
  Raw   = 100.000000
  Std.  = 100 
  Ind.  = NEGATIVE - 
------
readingNumber=3,
nAssayNumber=8,
eAssayFunction=1,
eDisplayPosition=3,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,
QuantitativeResultAsReadInStandardUnits=100.000000,
IndicatedQuantitativeResultInIndicatedUnits=100.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,

ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=100.000000,
IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="Flu B",
qualitativeResultText="NEGATIVE -",
quantitativeStandardValueText="100",

quantitativeStandardUnitsText="",
indicatedValueText="NEGATIVE -",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
RESULT 3 (OK_STATUS)
  Name  = OBC
  Type  = ASSAY_SIGNAL_TYPE_CONTROL
  Raw   = 500.000000
  Std.  = 500 
  Ind.  = Valid 
------
readingNumber=4,
nAssayNumber=19,
eAssayFunction=3,
eDisplayPosition=0,
eBlock=0,
eErrorCode=0,
bRelevantOnBoardControlsValid=1,
eQualitativeResultBinary=1,

QuantitativeResultAsReadInStandardUnits=500.000000,
IndicatedQuantitativeResultInIndicatedUnits=500.000000,
ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange=0,
ConversionFactor=1.000000,
ConversionOffset=0.000000,
AnalyticalRangeUpperLimit=0.000000,
AnalyticalRangeLowerLimit=0.000000,
NormalRangeUpperLimitOrQCUpperLimitRange=0.000000,
NormalRangeLowerLimitOrQCLowerLimitRange=0.000000,
NormalRangeUpperLimit2=0.000000,
NormalRangeLowerLimit2=0.000000,
eRangeresult=0,
RawSignalValue=500.000000,

IntegrationTimeUsed=0,
ePassOrFailIfQCTestUse=0,
qcTargetValue=0.000000,
assayName="OBC",
qualitativeResultText="Valid",
quantitativeStandardValueText="500",
quantitativeStandardUnitsText="",
indicatedValueText="Valid",
indicatedUnitsText="",
normalQcUpperText="",
normalQcLowerText="",
qcTargetText="",

------
COMMENT
------
fUserAcceptOrReject=1,
numberOfStandardComments=0,
qcOverrideCommentText=""
freeFormCommentText=""
fResultWasAutoSaved=0,

-----------------------------------------------------------
END TEST RESULT STRUCT
-----------------------------------------------------------"""
#endregion

""" Dictionaries to show mapping between Data Block Definitions parameters & TR SHOW output parameters, for verification
    of V5P2-SSYSREQ-14417. Does not include parameters for future milestones or those that have been removed.
    P0018-DOUT-00006 R16 POC: Communication: Data Block Definitions"
    Related requirements in comments. Please update this when the document is up-revved (currently R16)
    """
TR_PARAMS = {  # Section 8.1 Test Result Block
    "Operator GUID": "UserOperatorGuid",
    "Instrument Serial Number": "serialNumber",  # V5P2-SSYSREQ-14392, value is never correct: POCBUG-1132
    "Test Sequence Number": "testSequenceNumber",  # V5P2-SSYSREQ-14389
    "Test Device Lot Number": "testDeviceLotNumber",  # V5P2-SSYSREQ-14393
    "Test Device Sequence Number": "testDeviceSequenceNumber",  # V5P2-SSYSREQ-14414
    "Test Purpose": "testPurpose",
    "Control Liquid Lot Number": "controlLiquidLotNumber",
    "Full Control Liquid Lot Number": "qualityControlNumber",
    "Control Level Number": "controlLevelNumber",
    "Patient Search ID": "patientSearchId",  # V5P2-SSYSREQ-14394
    "Test Type": "nTestTypeNumber",  # V5P2-SSYSREQ-14395
    "Test Device Expiry": "ExpiryTime",  # V5P2-SSYSREQ-14396
    "Time of Test": "TimeOfTest",  # V5P2-SSYSREQ-14397
    "Sample Type": "SampleType",
    # Below: V5P2-SSYSREQ-14398 - Currently always 0, see POCBUG-2299.  We verify its presence but not the value
    "Instrument Calibration Result": "nInstrumentCalibrationResult",
    "Instrument Calibration Good/Bad": "instrumentCalibrationStatus",  # 0 Good, 1 Bad, 2 Illegal, 3 Error
    "Number of Measurements": "totalNumberOfMeasurements",  # V5P2-SSYSREQ-14391
    "QC Overall Passed or Failed": "fQCOverall",
    "Error Code": "testErrorCode",  # V5P2-SSYSREQ-14399
    "Result Flags (accept)": "fUserAcceptOrReject",
    "Result Flags (auto save)": "fResultWasAutoSaved",
    "Control Level Name": "controlLevelName",
    "User (Operator) Name": "name",  # V5P2-SSYSREQ-14400 comes under 'USER' section
    # "Test Type (name)": None,  # V5P2-SSYSREQ-14401 could not find in TR SHOW, see POC-19562
    "QC Policy Override Comment Text": "qcOverrideCommentText",
    "Free Form Comment Text": "freeFormCommentText",  # V5P2-SSYSREQ-14402

    # Below from Section 5.2 Patient Search Result Block (Encrypted)
    "Patient GUID": "patientGuid",
    "Patient DOB Day": "dob(dd-mm-yyyy)",  # V5P2-SSYSREQ-14415
    "Patient DOB Month": "dob(dd-mm-yyyy)",  # V5P2-SSYSREQ-14415
    "Patient DOB Year": "dob(dd-mm-yyyy)",  # V5P2-SSYSREQ-14415
    "Patient Gender": "gender",  # V5P2-SSYSREQ-14415
    # "Patient Ref No 1": None, V5P2-SSYSREQ-14415 Can't find in TR SHOW, see POC-19562
    # "Patient Ref No 2": None,  # Not fully implemented, omitting
    "Patient 1st Name": "forename",  # V5P2-SSYSREQ-14415
    "Patient Family Name": "surname",  # V5P2-SSYSREQ-14415

    # Below from Section 8.1.2 "Each Measure (Encrypted)"
    # "Measurement Number": None,  Can't find this in TR SHOW output, see POC-19562
    "Reading number": "readingNumber",
    "Assay Number": "nAssayNumber",  # V5P2-SSYSREQ-14403
    "Assay Function": "eAssayFunction",  # V5P2-SSYSREQ-14404
    "Display Position": "eDisplayPosition",  # V5P2-SSYSREQ-14405
    "Error code": "eErrorCode",  # V5P2-SSYSREQ-14406
    "Relevant on-board controls valid": "bRelevantOnBoardControlsValid",
    "Qualitative result Binary": "eQualitativeResultBinary",
    "Quantitative Result as Read in Standard Units": "QuantitativeResultAsReadInStandardUnits",  # V5P2-SSYSREQ-14407
    "Indicated Quantitative Result in Indicated Units": "IndicatedQuantitativeResultInIndicatedUnits",
    "Read result was limited by cal file or institution analytic range": "ReadResultWasLimitedByCalFileOrInstitutionAnalyticRange",
    "Conversion Factor": "ConversionFactor",
    "Conversion Offset": "ConversionOffset",
    "Analytical range upper limit": "AnalyticalRangeUpperLimit",  # V5P2-SSYSREQ-14408
    "Analytic range lower limit": "AnalyticalRangeLowerLimit",  # V5P2-SSYSREQ-14409
    "Normal range upper limit or QC Upper Limit Range": "NormalRangeUpperLimitOrQCUpperLimitRange",
    "Normal range lower limit or QC Lower Limit Range": "NormalRangeLowerLimitOrQCLowerLimitRange",
    "QC Target Value": "qcTargetValue",  # V5P2-SSYSREQ-18042, V5P2-SSYSREQ-22297
    "Raw signal value": "RawSignalValue",  # V5P2-SSYSREQ-14410
    "Integration time used": "IntegrationTimeUsed",  # V5P2-SSYSREQ-14411
    "Pass or fail if QC Test use": "ePassOrFailIfQCTestUse",
    "Assay Name": "assayName",  # V5P2-SSYSREQ-14412
    "Qualitative Result Value Text": "qualitativeResultText",
    "Quantitative Standard Units Text": "quantitativeStandardUnitsText",  # V5P2-SSYSREQ-14413, V5P2-SSYSREQ-16113
    "Indicated Units Text": "indicatedUnitsText",  # V5P2-SSYSREQ-16112, V5P2-SSYSREQ-17738, V5P2-SSYSREQ-17736
    "Quantitative Standard Value Text": "quantitativeStandardValueText",  # V5P2-SSYSREQ-17741
    "Indicated Value Text": "indicatedValueText",  # V5P2-SSYSREQ-17740
    # "Indicated Decimal Value Text": None,  This was never intended to be part of test result structure, see POC-19566
    "Normal range upper limit or QC Upper Limit Range Text": "normalQcUpperText",
    "Normal range lower limit or QC lower Limit Range Text": "normalQcLowerText",
    "QC Target Value Text": "qcTargetText"
}

class TestResult(BaseTestImmuno):
    # Jama V5P2-SSYSVRF-16558
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestResult, cls).setup_class()
        cls.do_login_admin()
        cls.set_decimal_separator('comma')

    def setup(self):
        pass  # Not required

    def teardown(self):
        pass  # Not required

    def lot_already_installed(self, lot_number):
        try:
            self.check_lot_file_presence(str(lot_number), should_be_deleted=False)
        except AssertionError:
            return False
        return True

    def time_of_log_line(self, line):
        """
        Return the time of a console log message as a datetime object.
        @param line: str: log line with timestamp
        @return: datetime: date and time of the log line.
        """
        match = re.search(REGEXP_TIMESTAMP, line)
        timestamp = match.group(0)
        return self.console_datetime(timestamp)

    def get_time_tst_was_run(self, test_run_log):
        """
        Find the start of a test in the console log and return the timestamp.  This is the 'time of test' as stored in
        the test result.
        @param: test_run_log: str: console log from a patient test or qc test
        @return: datetime: date and time of the log line.
        """
        TEST_START_LOG_LINE = "MEAS_STATE_TEST_PREPARE -> MEAS_STATE_TEST_RUN"
        test_run_log = test_run_log.splitlines()
        for line in test_run_log:
            if TEST_START_LOG_LINE in line:
                self.logging.info("Found test start line: {}".format(line))
                return self.time_of_log_line(str(line))

        return ""

    TEST_SCENARIOS = [
        # name, expected result, lot file
        (
            "Quantitative CRP QC", CRP_QC_RESULT, "dry_lcf_lct/Dry_CRP_v11_Plasma35o0_QCPass_NoBiasCheck.lct", {}
        ),
        (
            "Quantitative CRP Patient", CRP_PT_RESULT, "dry_lcf_lct/Dry_CRP_v11_Plasma35o0_QCPass_NoBiasCheck.lct",
            {'patient_id': "12-34-56", 'first_name': "Boaty", 'last_name': "McBoatface"}
        ),
        (
            "Quantitative HbA1C QC", HBA1C_QC_RESULT, "dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct", {}
        ),
        (
            "Quantitative HbA1C Patient", HBA1C_PT_RESULT, "dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct",
            {'patient_id': "/12345,67890-AB.Z", 'first_name': "-=(#)%,?!'/+<>@.~8Wq", 'last_name': "Bonham-Carter"}
        ),
        (
            "Qualitative Ultra QC", ULTRA_QC_RESULT, "dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct", {}
        ),
        (
            "Qualitative Ultra Patient", ULTRA_PT_RESULT, "dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct",
            {'patient_id': ".CDEFG-HIJKL,M-n/o", 'first_name': "Kelly-Anne", 'last_name': "1234567890ABCdefGHIk"}
        ),
        (
            "Panel Fluvid QC", FLUVID_QC_RESULT, "/dry_lcf_lct/V7_DRY_CovidFluAB.lct", {}
        ),
        (
            "Panel Fluvid Patient", FLUVID_PT_RESULT, "/dry_lcf_lct/V7_DRY_CovidFluAB.lct",
            {'patient_id': "-pqrst/uvwxy.123-", 'first_name': "12345<LmNoP>qRs0.z3V", 'last_name': "Fry"}
        ),
    ]

    @parameterized.expand(TEST_SCENARIOS)
    def test_result(self, name, result, lot_file, patient_details):
        self.log_start("Test data in result matches expectation for {}".format(name))

        # Populate expected test result
        expected_result = TestResultFile(result, result_num=False)
        expected_result.tst_sequence_number = self.get_tsn_of_next_test()

        self.logging.info(TEST_STEP + "Run test")
        if self.lot_already_installed(expected_result.tst_device_lot_number):
            lot_file = ""  # Only install the lot file if it isn't already present

        if "QC" in name:  # QC test
            test_run_log = self.run_dry_qc_test(
                error_condition=ERROR_IMMUNO_PROCESSING,
                strip_lot=(expected_result.tst_device_lot_number, "100001"),
                lot_file=lot_file,
                qc_lot_number=expected_result.full_qc_number,
                script_timeout=150,
                clear_timestamps=False
            )
            assert test_run_log, ASSERTION_ERROR + "QC test did not generate a result"
        else:  # Patient test
            expected_result.patient_search_id = int(self.get_stickies()['stickyPatientSearchId']) + 1

            test_run_log = self.run_dry_patient_test(
                error_condition=ERROR_IMMUNO_PROCESSING,
                patient_id=patient_details['patient_id'],
                first_name=patient_details['first_name'],
                last_name=patient_details['last_name'],
                strip_lot=(expected_result.tst_device_lot_number, "100001"),
                lot_file=lot_file,
                test_type=TEST_TYPES[expected_result.tst_type_number],
                sample_type=expected_result.sample_type,
                script_timeout=150,
                clear_timestamps=False)
            assert test_run_log, ASSERTION_ERROR + "Patient test did not generate a result"

        expected_result.time_of_tst = self.get_time_tst_was_run(test_run_log)

        actual_result = TestResultList().get_last_result()

        self.logging.info(TEST_STEP + "Verify test result has all expected parameters")
        actual_result_dict = actual_result._convert_config_to_dict()
        actual_result_parameters = [key for section_dict in actual_result_dict.values() for key in section_dict.keys()]
        for expected_param in TR_PARAMS.values():
            self.logging.info("Checking {}".format(expected_param))
            assert expected_param.lower() in actual_result_parameters, \
                ASSERTION_ERROR + "{} param was not found in qc result".format(expected_param)

        self.logging.info(TEST_STEP + "Verify test result values are as expected")
        assert actual_result.is_matching(expected_result), ASSERTION_ERROR + "Test result does not match expected"
        self.log_complete()
