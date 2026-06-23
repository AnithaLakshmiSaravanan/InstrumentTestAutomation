def nottest(func):
    """Decorator to mark a function or method as *not* a test
    Declared here so that we don't need to depend on the nose library
    """
    func.__test__ = False
    return func
