"""Daily flashcard scheduling. Dates follow the local server's calendar."""
from datetime import date, timedelta


def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS revision_cards (
        lesson TEXT PRIMARY KEY,
        repetitions INTEGER NOT NULL,
        interval_days INTEGER NOT NULL,
        ease REAL NOT NULL,
        due TEXT NOT NULL,
        last_review TEXT,
        reviews INTEGER NOT NULL
    )""")
    db.execute('CREATE INDEX IF NOT EXISTS revision_due ON revision_cards(due)')


def schedule(previous, grade, today):
    """SM-2 intervals with immediate retries for a forgotten answer."""
    if type(grade) is not int or grade not in (1,3,4,5):
        raise ValueError('Choose Again, Hard, Good or Easy.')
    reps = previous['repetitions'] if previous else 0
    ease = previous['ease'] if previous else 2.5
    if grade == 1:
        reps, days = 0, 0
    else:
        reps += 1
        if reps == 1:
            days = 1
        elif reps == 2:
            days = 6
        else:
            days = min(3650, round(previous['interval_days'] * ease))
    gap = 5 - grade
    ease = round(max(1.3, ease + 0.1 - gap * (0.08 + gap * 0.02)), 2)
    return dict(repetitions=reps, interval_days=days, ease=ease,
                due=(today + timedelta(days=days)).isoformat(), last_review=today.isoformat(),
                reviews=(previous['reviews'] if previous else 0) + 1)


class Revision:
    def __init__(self, store, cards):
        self.store = store
        self.ids = {card['id'] for card in cards}

    def state(self):
        with self.store.connect() as db:
            cards = {r['lesson']: dict(r) for r in db.execute('SELECT * FROM revision_cards')}
        return {'today': date.today().isoformat(), 'cards': cards}

    def change(self, payload):
        if not isinstance(payload, dict):
            raise ValueError('Expected a revision action.')
        today = date.today()
        if payload.get('action') == 'migrate':
            known = payload.get('known')
            if not isinstance(known, dict) or any(
                    k not in self.ids or type(v) is not bool for k,v in known.items()):
                raise ValueError('Invalid saved flashcard state.')
            # Multiple browser profiles may have the same cards. Preserve
            # the first import and never overwrite subsequent SQLite reviews.
            with self.store.connect() as db:
                db.executemany("""INSERT OR IGNORE INTO revision_cards
                    (lesson,repetitions,interval_days,ease,due,last_review,reviews)
                    VALUES(?,?,?,2.5,?,NULL,0)""",
                    [(k,int(v),int(v),(today+timedelta(days=int(v))).isoformat())
                     for k,v in known.items()])
            return self.state()
        ident = payload.get('lesson')
        if (payload.get('action') != 'rate' or not isinstance(ident,str)
                or ident not in self.ids or type(payload.get('reviews')) is not int):
            raise ValueError('Invalid revision card or action.')
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM revision_cards WHERE lesson=?',(ident,)).fetchone()
            if payload['reviews'] != (row['reviews'] if row else 0):
                raise ValueError('This card changed in another tab. Reload before reviewing it.')
            grade = payload.get('grade')
            if row and row['due'] > today.isoformat() and grade != 1:
                raise ValueError('This card is already scheduled. Choose Again to reset it.')
            card = dict(lesson=ident, **schedule(row,grade,today))
            db.execute("""INSERT INTO revision_cards
                (lesson,repetitions,interval_days,ease,due,last_review,reviews)
                VALUES(:lesson,:repetitions,:interval_days,:ease,:due,:last_review,:reviews)
                ON CONFLICT(lesson) DO UPDATE SET repetitions=:repetitions,
                interval_days=:interval_days,ease=:ease,due=:due,last_review=:last_review,
                reviews=:reviews""", card)
        return {'today':today.isoformat(), 'card':card}
