Introduction
############

The Framework goal is to automate the testing of the cobas lumira software under
varying electrical conditions of the cobas lumira unit.

The design is such that a test can call on various methods creating hardware
states that are possible both under normal use cases and exceptional
conditions.

The intention is to be able to allow the Software responses to be logged and
verified in a repeatable manner.

The Framework is intended to be modular making it extensible


Notes.
******

There are a number of outstanding pre requisites that must be achieved in the
cobas lumira project in order to complete the framework, these include both hardware
and software implementations.


Scope.
******

*  WILL test against requirements specified in the SRS.
*  WILL provide test coverage of software integration at the interface level
   between items of SOUP and other such supporting software, where hardware
   must be provisioned as a dependency to the supporting software.
*  WILL provide test coverage of software integration at the interface level
   between items of SOUP and other such supporting software, where third party
   software or systems must be provisioned as a dependency to the supporting
   software.
*  WILL provide for means to maintain traceability, record test executions and
   archive results where appropriate.
*  WILL provide for means to produce reports against test statistics
   where appropriate.
*  WILL integrate as a part of the software development build pipeline.


*  WILL NOT test against design (I.E. implementation criteria. This is covered
   by code review and unit test).
*  WILL NOT test against API specifications (I.E. module interfaces.
   This is covered by sub-system integration testing).
*  WILL NOT test against use cases (I.E. it does not provide coverage for UAT).
*  WILL NOT test at the system level (I.E. it will NOT test workflow, hardware,
   peripherals or other such items outside of the definition of the embedded
   software minus the GUI).


*  MAY SUPPORT UI testing, by provisioning the means to access UI level API
   interactions, as made available via the debug port.
*  MAY SUPPORT hardware testing, where simulation of user interactions may be
   useful in repetitive or automated hardware test efforts.
*  MAY SUPPORT system testing, where simulation of user interactions may be
   useful in repetitive or automated system test efforts.
*  MAY SUPPORT performance/stress testing, where repetitive or automated
   interactions would aid test efforts.

.. note::

   This list is not exhaustive, but is supposed to be formative to the framework
   development process.


