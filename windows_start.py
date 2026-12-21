"""Start CodeQuest locally and open the browser only after a verified response."""
import argparse, errno, json, os, sqlite3, sys, threading, webbrowser
from urllib.request import build_opener, ProxyHandler
from pathlib import Path

def check_installation():
    with sqlite3.connect(':memory:') as db:
        version = db.execute('SELECT sqlite_version()').fetchone()[0]
    db.close()
    print(f'Python {sys.version.split()[0]} ({sys.executable}), SQLite {version}')
    try:
        import tkinter
        print('Tcl/Tk', tkinter.TkVersion)
    except ImportError:
        print('Tcl/Tk missing. Modify the Python installation for desktop approval.')
    from engine.runner_windows import TOOLS, binary, jscompiler, science_path
    print('Optional tools detected locally (missing tools do not prevent study)')
    for name in sorted({tool for tools in TOOLS.values() for tool in tools}):
        path = jscompiler() if name == "tsc" else binary(name)
        if name == 'bash' and path and 'system32' in path.lower():
            path = None
        print(f'  {name}: {path or "not found"}')
    if science_path():
        print(f'  Scientific Python folder: {science_path()}')


def open_browser(url):
    try:
        if webbrowser.open(url):
            return
    except (OSError, webbrowser.Error):
        pass
    if sys.platform == 'win32':
        try:
            os.startfile(url)
            return
        except OSError:
            pass
    print('Open the address above in your browser.')


def start():
    parser = argparse.ArgumentParser()
    parser.add_argument('port', type=int, nargs='?', metavar='PORT')
    parser.add_argument('--port', type=int, dest='named_port')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--trusted', action='store_true', help='Enable trusted local execution for this session.')
    parser.add_argument('--direct', action='store_true', help='Skip per-run Tkinter approval modals while keeping Job Object limits (implies --trusted).')
    parser.add_argument('--localhost', action='store_true', help='Prefer http://localhost:<port>/ URL and default port 3000.')
    args = parser.parse_args()
    if args.check:
        return check_installation()
    if args.trusted or args.direct:
        os.environ['CQ_WINDOWS_RUNNER'] = '1'
    if args.direct:
        os.environ['CQ_WINDOWS_NO_PROMPT'] = '1'
    if args.port is not None and args.named_port is not None:
        parser.error('Specify only one port.')
    port = args.port if args.port is not None else args.named_port
    if port is not None and not 1024 <= port <= 65535:
        parser.error('Choose a port between 1024 and 65535.')
    preferred = port if port is not None else (3000 if args.localhost else 8765)
    from app import make_server
    server = None
    try:
        server = make_server(preferred)
    except OSError as exc:
        if exc.errno != errno.EADDRINUSE and getattr(exc,'winerror',None) not in (10013,10048):
            raise
        print(f'Port {preferred} is busy or reserved.')
        if port is not None and not args.localhost:
            sys.exit('Choose another port, for example start.bat 9001.')
        if args.localhost:
            for candidate in range(preferred + 1, min(preferred + 20, 65535)):
                try:
                    server = make_server(candidate)
                    print(f'Using fallback port {candidate}.')
                    break
                except OSError as next_exc:
                    if next_exc.errno != errno.EADDRINUSE and getattr(next_exc,'winerror',None) not in (10013,10048):
                        raise
        if server is None:
            print('Selecting a free local port.')
            server = make_server(0)
    host = 'localhost' if args.localhost else '127.0.0.1'
    url = f'http://{host}:{server.server_port}/'
    health_url = f'http://127.0.0.1:{server.server_port}/api/health'
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with build_opener(ProxyHandler({})).open(health_url,timeout=8) as r:
            if json.load(r).get('status')!='ok':raise RuntimeError('Startup check failed')
        print('CodeQuest is ready. Open '+url,flush=True)
        if sys.platform == 'win32':
            from engine.runner_windows import enabled, direct_mode, WARNING, OPT_IN
            if direct_mode():
                print('Direct local execution enabled (Job Object CPU/memory/process/time limits; no filesystem/network isolation).',flush=True)
            else:
                print(WARNING if enabled() else OPT_IN + ' You can also use start.bat --trusted.')
        print('Keep this window open. Press Ctrl+C to stop.',flush=True)
        if not args.no_browser:
            open_browser(url)
        threading.Event().wait()
    except KeyboardInterrupt:pass
    finally:server.shutdown();server.server_close()
if __name__=='__main__':
    try:start()
    except Exception:
        import traceback
        log=Path(__file__).with_name('startup-error.txt')
        message=traceback.format_exc()
        print(message)
        log.write_text(message,encoding='utf-8')
        sys.exit(1)
