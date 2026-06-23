from framework.config.dynamic import Dynamic

class DynamicMeta(type):
    """
    A metaclass such as this allows us to configure class variables (see ui_strings.py) that return a dynamic value
    and yet appear as string types to normal code
    """
    def __getattribute__ (cls, name):
        attr = super().__getattribute__(name)  # Get the attribute from the instance
        if isinstance(attr, Dynamic):     # If it's a Dynamic, return its `val`
            return attr.val
        return attr

class DynamicConfig(metaclass=DynamicMeta):
    """
    DynamicConfig can be used to declare a class that has class variables of type Dynamic that will behave as strings
    when referenced.

    The magic is in the metaclass DynamicMeta, so this class has no content for itself
    """
    pass
