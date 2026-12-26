"""Automated SQLite snapshot, integrity verification, and safe restore tool.

Usage:
    python tools/backup.py snapshot [--db data/progress.sqlite3] [--keep 10]
    python tools/backup.py list [--db data/progress.sqlite3]
    python tools/backup.py verify <backup_file>
    python tools/backup.py restore <backup_file> [--db data/progress.sqlite3] --confirm
"""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import re
import sqlite3
import sys
import threading

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / 'data' / 'progress.sqlite3'
REQUIRED_TABLES = {'progress'}


def snapshot(db_path=DEFAULT_DB, keep=10):
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f'Database not found: {db_path}')
    folder = db_path.parent / 'backups'
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    target = folder / f'{db_path.name}.{stamp}.sqlite3'
    temp = target.with_suffix('.tmp')
    with closing(sqlite3.connect(db_path, timeout=15)) as src, closing(sqlite3.connect(temp)) as dst:
        src.backup(dst)
    if not verify(temp)['ok']:
        temp.unlink(missing_ok=True)
        raise RuntimeError('Backup integrity verification failed.')
    temp.replace(target)
    pattern = re.escape(db_path.name) + r'\.\d{8}-\d{6}-\d{6}\.sqlite3'
    old_files = sorted(f for f in folder.iterdir() if re.fullmatch(pattern, f.name))
    for old in old_files[:-max(1, keep)]:
        old.unlink(missing_ok=True)
    return target


def list_backups(db_path=DEFAULT_DB):
    db_path = Path(db_path)
    folder = db_path.parent / 'backups'
    if not folder.exists():
        return []
    pattern = re.escape(db_path.name) + r'\.\d{8}-\d{6}-\d{6}\.sqlite3'
    items = sorted((f for f in folder.iterdir() if re.fullmatch(pattern, f.name)), reverse=True)
    return [{'path': str(f), 'name': f.name, 'bytes': f.stat().st_size} for f in items]


def verify(backup_path):
    backup_path = Path(backup_path)
    if not backup_path.exists():
        return {'ok': False, 'error': 'Backup file not found.'}
    with closing(sqlite3.connect(backup_path)) as db:
        check = db.execute('PRAGMA integrity_check').fetchone()[0]
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    missing = sorted(REQUIRED_TABLES - tables)
    ok = (check == 'ok') and not missing
    return {'ok': ok, 'integrity': check, 'tables': sorted(tables), 'missing': missing}


def restore(backup_path, db_path=DEFAULT_DB, *, confirm=False):
    if not confirm:
        raise ValueError('Refusing restore without confirm=True (--confirm).')
    backup_path = Path(backup_path)
    db_path = Path(db_path)
    ver = verify(backup_path)
    if not ver['ok']:
        raise ValueError(f'Backup failed integrity check: {ver}')
    safety = None
    if db_path.exists():
        safety = snapshot(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    temp = db_path.with_suffix('.restore.tmp')
    with closing(sqlite3.connect(backup_path)) as src, closing(sqlite3.connect(temp)) as dst:
        src.backup(dst)
    post = verify(temp)
    if not post['ok']:
        temp.unlink(missing_ok=True)
        raise RuntimeError(f'Restored database failed integrity check: {post}')
    temp.replace(db_path)
    return {'ok': True, 'restored_from': str(backup_path), 'target': str(db_path), 'safety_backup': str(safety) if safety else None}


class BackupScheduler:
    """Periodic daemon thread taking rotated online SQLite snapshots."""
    def __init__(self, db_path, interval_sec=86400, keep=10):
        self.db_path = Path(db_path)
        self.interval_sec = int(interval_sec)
        self.keep = int(keep)
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        if self.interval_sec <= 0 or self._thread is not None:
            return
        def loop():
            while not self._stop.wait(self.interval_sec):
                try:
                    snapshot(self.db_path, keep=self.keep)
                except Exception:
                    pass
        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
            self._thread = None


def main(argv=None):
    parser = argparse.ArgumentParser(description='CodeQuest SQLite backup and restore tool.')
    sub = parser.add_subparsers(dest='cmd', required=True)
    p_snap = sub.add_parser('snapshot')
    p_snap.add_argument('--db', default=str(DEFAULT_DB))
    p_snap.add_argument('--keep', type=int, default=10)
    p_list = sub.add_parser('list')
    p_list.add_argument('--db', default=str(DEFAULT_DB))
    p_ver = sub.add_parser('verify')
    p_ver.add_argument('backup')
    p_res = sub.add_parser('restore')
    p_res.add_argument('backup')
    p_res.add_argument('--db', default=str(DEFAULT_DB))
    p_res.add_argument('--confirm', action='store_true')
    args = parser.parse_args(argv)
    if args.cmd == 'snapshot':
        out = snapshot(args.db, keep=args.keep)
        print(f'Created verified snapshot: {out}')
    elif args.cmd == 'list':
        for item in list_backups(args.db):
            print(f"{item['name']}  ({item['bytes']} bytes)")
    elif args.cmd == 'verify':
        res = verify(args.backup)
        print(res)
        sys.exit(0 if res['ok'] else 1)
    elif args.cmd == 'restore':
        res = restore(args.backup, args.db, confirm=args.confirm)
        print(f"Restored {res['target']} from {res['restored_from']} (safety: {res['safety_backup']})")


if __name__ == '__main__':
    main()
