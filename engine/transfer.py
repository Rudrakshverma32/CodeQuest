"""Local profile snapshots. Only server-defined tables and columns reach SQL."""
from contextlib import closing
from datetime import date, datetime
import json
import re
import sqlite3
import threading
import time
import uuid

from .adventure import SKINS
from .jobs import EXERCISES
from .workshop import validate_files, valid_name

TABLES = ('progress', 'coding', 'adventure_events', 'adventure_profile',
          'workshop', 'workshop_versions', 'revision_cards')
MAX_BYTES = 256 * 1024 * 1024


def backup(path):
    if not path.exists():
        return
    folder = path.parent / 'backups'
    folder.mkdir(exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    target = folder / f'{path.name}.{stamp}.sqlite3'
    temp = target.with_suffix('.tmp')
    with closing(sqlite3.connect(path)) as source, closing(sqlite3.connect(temp)) as dest:
        source.backup(dest)
    temp.replace(target)
    pattern = re.escape(path.name) + r'\.\d{8}-\d{6}-\d{6}\.sqlite3'
    for old in sorted(f for f in folder.iterdir() if re.fullmatch(pattern, f.name))[:-5]:
        old.unlink()


def check(ok):
    if not ok:
        raise ValueError('Invalid or incompatible CodeQuest profile.')


def validate(table, row, lessons, cards, projects):
    for key, value in row.items():
        if key in ('solved', 'revealed', 'bookmark', 'id') and not table.startswith('workshop'):
            check(type(value) is int and value in (0, 1))
        elif key in ('attempts', 'hints', 'repetitions', 'reviews', 'rev', 'interval_days', 'goal'):
            check(type(value) is int and 0 <= value <= 2147483647)
        elif key == 'ease':
            check(type(value) in (int, float) and 1.3 <= value <= 1e9)
        elif value is None and (key == 'last_review' or (key == 'draft' and table == 'coding')):
            continue
        else:
            check(isinstance(value, str))
            if key in ('day', 'due', 'last_review'):
                check(date.fromisoformat(value).isoformat() == value)
            elif key in ('created', 'updated'):
                check(str(datetime.strptime(value, '%Y-%m-%d %H:%M:%S')) == value)
            elif key in ('id', 'project'):
                check(re.fullmatch('[0-9a-f]{32}', value))
            elif key in ('draft', 'notes'):
                check(len(value.encode()) <= 24000 if table == 'coding' else len(value) <= 8000)
    if table in ('progress', 'coding'):
        known = lessons if table == 'progress' else EXERCISES
        check(row['lesson'] in known and row['hints'] <= len(known[row['lesson']]['hints']))
    elif table == 'revision_cards':
        check(row['lesson'] in cards and row['interval_days'] <= 3650)
    elif table == 'adventure_events':
        check(row['kind'] in ('theory', 'coding'))
        check(row['lesson'] in (lessons if row['kind']=='theory' else EXERCISES))
    elif table == 'adventure_profile':
        check(row['id']==1 and 1 <= row['goal'] <= 10 and row['skin'] in SKINS)
    else:
        check(valid_name(row['name']) == row['name'])
        validate_files(json.loads(row['files']))
        if table == 'workshop':
            check(row['rev'] > 0)
            projects[row['id']] = 0
            check(len(projects) <= 100)
        else:
            check(row['project'] in projects)
            projects[row['project']] += 1
            check(projects[row['project']] <= 10)


def _assert_table(table):
    if table not in TABLES:
        raise ValueError('Disallowed table name.')
    return table


class Transfer:
    def __init__(self, coding, lessons, cards):
        self.coding, self.lessons, self.cards = coding, lessons, cards
        self.lock = threading.Lock()
        self.token = None
        self.parts = []

    def export(self):
        with self.coding.store.connect() as db:
            db.execute('BEGIN')
            tables = {t: [dict(r) for r in db.execute(f'SELECT * FROM "{_assert_table(t)}" ORDER BY rowid')]
                      for t in TABLES}
        return dict(format='codequest-1', tables=tables)

    def upload(self, payload):
        # One bounded, ordered upload per server. Existing HTTP limits still apply.
        with self.lock:
            if payload.get('action') == 'begin':
                self.token = uuid.uuid4().hex
                self.parts = []
                self.size = 0
                self.expires = time.monotonic() + 600
                return dict(token=self.token)
            check(self.token and payload.get('token') == self.token and time.monotonic() < self.expires)
            if payload.get('action') == 'append':
                part = payload['part']
                check(isinstance(part, str) and part and payload['index'] == len(self.parts))
                self.size += len(part.encode())
                check(self.size <= MAX_BYTES and len(self.parts) < 12000)
                self.parts.append(part)
                return dict(received=len(self.parts))
            check(payload.get('action') == 'restore' and payload.get('confirm') is True)
            self.token = None
            parts, self.parts = self.parts, []
            profile = json.loads(''.join(parts))
            with self.coding.lock:
                check(all(job['done'] for job in self.coding.jobs.values()))
                return self.restore(profile)

    def restore(self, profile):
        check(isinstance(profile, dict) and profile.get('format') == 'codequest-1')
        tables, web = profile['tables'], profile['web']
        check(isinstance(web, dict) and set(web) == {'html', 'css'})
        check(all(isinstance(v, str) and len(v.encode('utf-16-le')) <= 48000 for v in web.values()))
        check(isinstance(tables, dict) and set(tables) == set(TABLES))
        store = self.coding.store
        with store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            projects = {}
            for table in TABLES:
                t = _assert_table(table)
                columns = [c[1] for c in db.execute(f'PRAGMA table_info("{t}")')]
                rows = tables[table]
                check(isinstance(rows, list))
                if table == 'adventure_profile':
                    check(len(rows) == 1)
                for row in rows:
                    check(isinstance(row, dict) and set(row) == set(columns))
                    validate(table, row, self.lessons, self.cards, projects)
            backup(store.path)
            for table in reversed(TABLES):
                db.execute(f'DELETE FROM "{_assert_table(table)}"')
            for table in TABLES:
                t = _assert_table(table)
                columns = [c[1] for c in db.execute(f'PRAGMA table_info("{t}")')]
                params = ','.join(':'+c for c in columns)
                db.executemany(f'INSERT INTO "{t}" VALUES ({params})', tables[table])
        return dict(web=web)

    def reset(self, payload):
        check(isinstance(payload, dict) and payload.get('confirm') == 'RESET')
        with self.coding.lock:
            check(all(job['done'] for job in self.coding.jobs.values()))
            store = self.coding.store
            with store.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                backup(store.path)
                existing = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                for table in reversed(TABLES):
                    if table in existing:
                        db.execute(f'DELETE FROM "{_assert_table(table)}"')
                if 'adventure_profile' in existing:
                    db.execute('INSERT INTO adventure_profile(id) VALUES (1)')
        return dict(ok=True, reset=True)
