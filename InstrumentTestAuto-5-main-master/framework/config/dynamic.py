from framework.config.ui_version import UIVersion


class Log(str):
    def __contains__(self, item):
        return super().__contains__(str(item))

class Dynamic():
    def __init__(self, dictionary):
        self._dictionary = dictionary  # Store the dictionary

    def __str__(self):
        return self.val

    @property
    def val(self):
        # Get the value from dictionary based on UIVersion.ui_version
        if UIVersion.ui_version is None:
            raise ValueError("UIVersion.ui_version has not been set!")
        elif UIVersion.ui_version not in self._dictionary:
            raise KeyError(f"UIVersion '{UIVersion.ui_version}' not found in Dynamic dictionary.")
        return self._dictionary[UIVersion.ui_version]

    def is_in(self, log):
        return self.val in log


if __name__ == "__main__":
    # Test code, not run when imported
    somevar = Dynamic({"old": "wibble", "new": "wobble"})
    UIVersion.ui_version = "new"

    print(somevar)
    log = "wobble jelly on a plate"
    print(somevar.is_in(log))
    print(somevar in Log(log))
    try:
        print(somevar in log)
    except TypeError:
        print("As expected, 'in' doesn't work")
