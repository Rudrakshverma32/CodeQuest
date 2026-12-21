"""Win32 resource limits. A Job Object does not isolate files or networking."""
import ctypes as ct
from ctypes import wintypes as w
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
from .memory import classify_memory

kernel = ct.WinDLL("kernel32", use_last_error=True)
SIZE = ct.c_size_t
I64 = ct.c_longlong
CAP = 65536
CREATE_SUSPENDED = 0x4


def api(name, restype, *args):
    fn = getattr(kernel, name)
    fn.restype, fn.argtypes = restype, args
    return fn


def checked(value):
    if not value:
        raise ct.WinError(ct.get_last_error())
    return value


class BasicAccounting(ct.Structure):
    _fields_ = [
        ("user", I64), ("kernel", I64), ("period_user", I64), ("period_kernel", I64),
        ("faults", w.DWORD), ("total", w.DWORD), ("active", w.DWORD), ("terminated", w.DWORD)]


class BasicLimits(ct.Structure):
    _fields_ = [
        ("process_time", I64), ("job_time", I64), ("flags", w.DWORD),
        ("min_ws", SIZE), ("max_ws", SIZE), ("active", w.DWORD),
        ("affinity", SIZE), ("priority", w.DWORD), ("scheduling", w.DWORD)]


class ExtendedLimits(ct.Structure):
    _fields_ = [
        ("basic", BasicLimits), ("io_counters", I64 * 6),
        ("process_memory", SIZE), ("job_memory", SIZE),
        ("peak_process", SIZE), ("peak_job", SIZE)]


class ThreadEntry(ct.Structure):
    _fields_ = [(key, w.DWORD) for key in
                ("size", "usage", "tid", "pid", "priority", "delta", "flags")]


H, D, P = w.HANDLE, w.DWORD, w.LPVOID
create_job = api("CreateJobObjectW", H, P, w.LPCWSTR)
set_info = api("SetInformationJobObject", w.BOOL, H, D, P, D)
query_info = api("QueryInformationJobObject", w.BOOL, H, D, P, D, P)
assign = api("AssignProcessToJobObject", w.BOOL, H, H)
terminate = api("TerminateJobObject", w.BOOL, H, w.UINT)
close = api("CloseHandle", w.BOOL, H)
open_process = api("OpenProcess", H, D, w.BOOL, D)
snapshot = api("CreateToolhelp32Snapshot", H, D, D)
first = api("Thread32First", w.BOOL, H, ct.POINTER(ThreadEntry))
next_thread = api("Thread32Next", w.BOOL, H, ct.POINTER(ThreadEntry))
open_thread = api("OpenThread", H, D, w.BOOL, D)
resume = api("ResumeThread", D, H)


def resume_primary(pid):
    # Popen closes the primary thread handle. The suspended process has
    # exactly one thread, which we reopen with THREAD_SUSPEND_RESUME only.
    snap = snapshot(4, 0)  # TH32CS_SNAPTHREAD
    if snap == H(-1).value:
        raise ct.WinError(ct.get_last_error())
    try:
        entry = ThreadEntry(ct.sizeof(ThreadEntry))
        found = first(snap, ct.byref(entry))
        while found:
            if entry.pid == pid:
                thread = checked(open_thread(2, False, entry.tid))
                try:
                    if resume(thread) != 1:
                        raise OSError("Could not resume the suspended worker.")
                    return
                finally:
                    close(thread)
            entry.size = ct.sizeof(entry)
            found = next_thread(snap, ct.byref(entry))
        raise OSError("Suspended worker thread was not found.")
    finally:
        close(snap)


def attach(job, pid, cpu, memory, building):
    limits = ExtendedLimits()
    # KILL_ON_JOB_CLOSE | PROCESS_MEMORY | ACTIVE_PROCESS | PROCESS_TIME
    limits.basic.flags = 0x2000 | 0x100 | 0x8 | 0x2
    limits.basic.active = 32 if building else 1
    limits.basic.process_time = cpu * 10_000_000
    limits.process_memory = memory
    checked(set_info(job, 9, ct.byref(limits), ct.sizeof(limits)))
    process = checked(open_process(0x101, False, pid))  # SET_QUOTA | TERMINATE
    try:
        checked(assign(job, process))
    finally:
        close(process)
    # Apply all eight UI restrictions before any worker instruction runs.
    ui = D(0xff)
    checked(set_info(job, 4, ct.byref(ui), ct.sizeof(ui)))


def environment(work, paths):
    root = Path(os.environ["SystemRoot"])
    env = {"SystemRoot": str(root), "WINDIR": str(root),
           "PATH": os.pathsep.join(map(str, [*paths, root / "System32", root])),
           "COMSPEC": str(root / "System32/cmd.exe"), "PYTHONUTF8": "1",
           "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1",
           "MPLBACKEND": "Agg", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
           "GOPROXY": "off", "GOTOOLCHAIN": "local", "GOCACHE": str(work / "go-cache"),
           "GOMAXPROCS": "2", "CGO_ENABLED": "0"}
    for name in ("TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE", "MPLCONFIGDIR"):
        env[name] = str(work)
    return env


def invoke(args, work, data, cancel, *, paths=(), building=False, science=False, packages=None):
    started = time.monotonic()
    cpu, wall, mb = (30, 75, 1536) if building else (8, 30, 1024) if science else (2, 6, 384)
    full = threading.Event()
    buffers = [bytearray(), bytearray()]

    def drain(stream, buf):
        while len(buf) < CAP:
            chunk = stream.read1(min(8192, CAP - len(buf)))
            if not chunk:
                return
            buf.extend(chunk)
        full.set()

    flags = CREATE_SUSPENDED | subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    status = None
    with tempfile.TemporaryFile() as stdin:
        stdin.write(data.encode("utf-8"))
        stdin.seek(0)
        job = checked(create_job(None, None))
        try:
            env = environment(work, paths)
            if science and packages:
                env['PYTHONPATH'] = str(packages)
                for index in (packages/'cq-fonts').glob('fontlist-v*.json'):
                    shutil.copyfile(index, work/index.name)
            with subprocess.Popen(args, stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  cwd=work, env=env, close_fds=True,
                                  creationflags=flags) as proc:
                readers = []
                try:
                    attach(job, proc.pid, cpu, mb << 20, building)
                    for stream, buf in zip((proc.stdout, proc.stderr), buffers):
                        reader = threading.Thread(target=drain, args=(stream, buf), daemon=True)
                        reader.start()
                        readers.append(reader)
                    resume_primary(proc.pid)
                    deadline = time.monotonic() + wall
                    while proc.poll() is None:
                        if cancel and cancel.is_set():
                            status = "Cancelled"
                        elif full.is_set():
                            status = "Output Limit Exceeded"
                        elif time.monotonic() >= deadline:
                            status = "Time Limit Exceeded"
                        if status:
                            break
                        time.sleep(.015)
                finally:
                    # Also kill compiler children that outlive their parent.
                    terminate(job, 1)
                    if proc.poll() is None:
                        proc.kill()  # Includes assignment failure while still suspended.
                    proc.wait()
                    for reader in readers:
                        reader.join()
                    # TerminateJobObject is asynchronous. Descendants can hold
                    # the workspace open after their output pipes have closed.
                    accounting = BasicAccounting()
                    deadline = time.monotonic() + 3
                    while True:
                        checked(query_info(job, 1, ct.byref(accounting), ct.sizeof(accounting), None))
                        if not accounting.active or time.monotonic() >= deadline:
                            break
                        time.sleep(.01)
                if full.is_set() and status != "Cancelled":
                    status = "Output Limit Exceeded"
                if proc.returncode and not status:
                    if accounting.user >= cpu * 10_000_000:
                        status = "Time Limit Exceeded"
        finally:
            close(job)
    def decode(buf):
        text = buf.decode("utf-8", "replace").replace("\r\n", "\n")
        # A replacement character can take more bytes than invalid input.
        return text.encode("utf-8")[:CAP].decode("utf-8", "ignore")

    stdout, stderr = map(decode, buffers)
    if not status:
        status = "OK" if proc.returncode == 0 else "Compilation Error" if building else "Runtime Error"
    response = dict(status=status, stdout=stdout, stderr=stderr, exit_code=proc.returncode,
                    ms=round((time.monotonic() - started) * 1000))
    return classify_memory(response, windows=True)
