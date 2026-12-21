/* Some Windows CRTs try to create tmpfile() in the drive root. Use the
   job's writable current directory and delete the file on close instead. */
#ifndef CQ_WINDOWS_STDIO_H
#define CQ_WINDOWS_STDIO_H
#include <stdio.h>
#include <windows.h>
static inline FILE *cq_tmpfile(void) {
    wchar_t path[MAX_PATH];
    if (!GetTempFileNameW(L".", L"cqt", 0, path)) return NULL;
    FILE *file = _wfopen(path, L"w+bD");
    if (!file) DeleteFileW(path);
    return file;
}
#define tmpfile cq_tmpfile
#endif
