"""Report recognizable allocation failures without guessing from a crash signal."""
import re

_DIAGNOSTIC = re.compile(
    r'^(?:MemoryError|java\.lang\.OutOfMemoryError|System\.OutOfMemoryException|'
    r'NoMemoryError|fatal error: out of memory|runtime: out of memory)\b'
    r'|\b(?:std::bad_alloc|cannot allocate memory|heap out of memory|'
    r'java\.lang\.OutOfMemoryError|System\.OutOfMemoryException|'
    r'allowed memory size of \d+ bytes exhausted|memory allocation of \d+ bytes failed)\b'
    r'|^(?:fatal error: )?out of memory\b',
    re.IGNORECASE | re.MULTILINE)


def classify_memory(response, *, windows=False):
    if response['status'] != 'Runtime Error':
        return response
    diagnostic = response['stderr']
    # STATUS_NO_MEMORY and STATUS_COMMITMENT_LIMIT are Windows-specific.
    if (windows and response['exit_code'] in (0xc0000017, 0xc000012d)) or _DIAGNOSTIC.search(diagnostic):
        message = 'Memory limit exceeded or allocation failed. Try using less memory.\n'
        response['stderr'] = (message + diagnostic).encode()[:65536].decode(errors='ignore')
    return response
