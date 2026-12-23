# Web port: there are no processes in a browser.
PIPE = -1
STDOUT = -2
class CalledProcessError(Exception):
    pass
def _unavailable(*args, **kwargs):
    raise OSError("subprocess is not available in a web browser")
Popen = call = check_call = check_output = _unavailable
