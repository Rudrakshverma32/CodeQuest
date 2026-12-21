"""Regenerate the live catalog inventory without executing any learner code."""
import argparse
import json
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import Store
from engine.adventure import Adventure
from engine.jobs import Coding
from engine.mentor import ERRORS
from engine.workshop import CAPSTONES, ENTRY_LANGUAGES, MAX_BYTES, MAX_FILES, TEMPLATES
from engine.version import VERSION


def unique(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError(f'Duplicate JSON key {key!r}')
        values[key] = value
    return values


def load(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'), object_pairs_hook=unique)


def ids(rows):
    keys = {row['id'] for row in rows}
    if not keys or len(keys) != len(rows):
        raise ValueError('Missing or duplicate catalog IDs')
    return keys


def build():
    courses = load('content/courses.json')
    lessons = [item for course in courses for item in course['lessons']]
    exercises = load('content/coding.json')
    cards = load('content/revision.json')
    guides = load('static/articles.json')
    ids(courses)
    lesson_ids = ids(lessons)
    if lesson_ids != set(exercises) or lesson_ids != ids(cards):
        raise ValueError('Lessons, exercises and revision cards must have matching IDs')
    if not ids(guides).issuperset(c['mastery_guide'] for c in courses):
        raise ValueError('Missing mastery guide')
    lab = list(exercises.values())
    languages = {item['language'] for item in lab}
    study = [item for item in lab if item.get('study_only')]
    js = (ROOT/'static/app.js').read_text(encoding='utf-8')
    journeys = js.split('const JOURNEYS=')[1].split('function elitePage')[0]
    routes = re.findall(r"^\s*\{id:'([^']+)',title:", journeys, re.MULTILINE)
    if not routes or len(routes) != len(set(routes)):
        raise ValueError('Cannot identify unique learning journeys')
    with tempfile.TemporaryDirectory() as folder:
        store = Store(Path(folder)/'inventory.db')
        Coding(store)
        adventure = Adventure(store, courses).state()

    return {
        'version': VERSION,
        'scope': f"{sum(c['curriculum_status']=='core_path_complete' for c in courses)} of {len(courses)} core paths complete.",
        'course_count': len(courses),
        'courses': [
            dict(id=c['id'], title=c['title'], lessons=len(c['lessons']),
                 full_curriculum=c['curriculum_status']=='core_path_complete',
                 curriculum_scope=c['curriculum_scope'], curriculum_status=c['curriculum_status'])
            for c in courses
        ],
        'output_exercises': len(lessons),
        'hints': sum(len(l['hints']) for l in lessons),
        'reference_snippets': sum(bool(l[k]) for l in lessons for k in ('snippet','example')),
        'mini_projects': sum(bool(l.get('project')) for l in lessons),
        'coding_lab': {
            'exercises': len(lab),
            'test_cases': sum(len(e['tests']) for e in lab),
            'hints': sum(len(e['hints']) for e in lab),
            'reference_solutions': sum(bool(e.get('solution')) for e in lab),
            'languages': sorted(languages),
            'study_only_languages': sorted(languages - {e['language'] for e in lab if not e.get('study_only')}),
            'executable_exercises': len(lab)-len(study),
            'study_only_exercises': len(study),
        },
        'revision_cards': len(cards),
        'assessment_questions': sum(bool(c['choices']) for c in cards),
        'visualizers': ['binary search', 'bubble sort', 'insertion sort', 'BFS'],
        'web_studio': {'static_preview': 'id="web-frame"' in js,
                       'scripts': False, 'draft_storage': 'browser localStorage'},
        'elite': {
            'advanced_lessons': sum(bool(l.get('elite')) for l in lessons),
            'original_guides': len(guides),
            'checkpoint_projects': sum(bool(l.get('elite') and l.get('project')) for l in lessons),
        },
        'learning_journeys': len(routes),
        'workshop': {
            'templates': len(TEMPLATES),
            'guided_multifile_projects': len((set(CAPSTONES) | {'budget'}) & TEMPLATES.keys()),
            'languages_run': sorted(set(ENTRY_LANGUAGES.values())),
            'max_files': MAX_FILES,
            'max_project_source_bytes': MAX_BYTES,
            'manual_versions_per_project': 10,
            'max_projects': 100,
        },
        'mentor': {
            'knowledge_entries': len(load('content/mentor.json')),
            'diagnostic_patterns': len(ERRORS),
            'modes': ['explain', 'debug', 'review', 'hint', 'practice'],
            'stores_conversations': False,
        },
        'adventure': {
            'regions': len(adventure['regions']),
            'boss_challenges': len(adventure['bosses']),
            'achievements': len(adventure['badges']),
            'avatar_skins': len(adventure['skins']),
            'calendar_days': len(adventure['calendar']),
            'daily_goal_range': [1,10],
            'weekly_goal': adventure['weekly_goal'],
            'activity': 'first successful unique exercise completions by local server date',
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Report stale output without writing')
    args = parser.parse_args()
    target = ROOT/'CONTENT_MANIFEST.json'
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=2)+'\n'
    if args.check:
        if not target.exists() or target.read_text(encoding='utf-8') != text:
            raise SystemExit('Stale inventory. Run python tools/build_manifest.py')
    else:
        target.write_text(text, encoding='utf-8', newline='\n')
    print(f"CodeQuest {VERSION}, {len(data['courses'])} courses, {data['output_exercises']} lessons, "
          f"{data['coding_lab']['test_cases']} coding cases")


if __name__ == '__main__':
    main()
