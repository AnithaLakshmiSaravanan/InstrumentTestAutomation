framework\.page_objects package
###############################


Module details
**************

The page objects package is a collection of object definitions for the UI.
objects are grouped into modules that represent pages within
the Freya application 'POC UI Detail Design' documentation.

Each object within the page has 4 properties assigned to it, the position
of the top left corner of the object is given as x,y coordinates and the
size of the object is given as width and height.

In order to derive the center of the object and click we provide the
definition here to be consumed by the framework convenience click method.

The format of the definitiaon for all objects is as follows::

   object_name=(x,y),(width,height)

   e.g. result_history_button_conn=(36,497),(183,80)

The definition is simply placed in the module corresponding to its page name or
if it is a shared object can be added to shared_objects

Additionally the pages are grouped into packages relating to their
function within the UI::

   alerts
   home_screen
   leyboard
   login
   patient_detail_entry


Each Package uses is  __init__.py to import its modules,
this allows the test interface to reference them at the package
level for imports.

   .. note:: You *Must* update the relevant __init__ file when adding any
      new module (page)