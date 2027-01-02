"""Replay the editing checks. This does not generate new prose or votes."""

import argparse
import hashlib
import json
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINT = HERE.parent / 'scripts' / 'michelin_lint.py'
SEEDS = {'U04': 4171, 'U05': 9389, 'U08': 2378, 'U09': 1957, 'U12': 4173, 'U15': 1645, 'U18': 8614}
ASSIGNMENTS = {
    1: {'U01': 'ABCJ', 'U02': 'DEFJ', 'U03': 'GHIJ'},
    2: {'U06': 'BJKL', 'U07': 'FHMN'},
    4: {'U10': 'OPQRS', 'U11': 'OPQRT'},
    6: {'U13': (17, 18, 19), 'U14': (20, 21, 22)},
    7: {'U16': (23, 24, 25, 26), 'U17': (27, 28, 29, 30)},
}
READERS = {1: ('U04', 'U05'), 2: ('U08', 'U09'), 4: ('U12',), 6: ('U15',), 7: ('U18',)}


def read_rows(name):
    return [json.loads(line) for line in (HERE / name).read_text(encoding='utf-8').splitlines()]


def blind_pairs(cases, revisions, reader):
    rng = random.Random(SEEDS[reader])
    order = list(revisions)
    rng.shuffle(order)
    # Preserve the original packet hashes. In the retest, counterbalance the
    # edit side across readers and within each stratum (edits vs controls).
    sides = {}
    if reader in READERS[2]:
        side_rng = random.Random(2301)
        for control in (False, True):
            group = [r for r in revisions if bool(cases[r[0]].get('control')) == control]
            side_rng.shuffle(group)
            for i, item in enumerate(group):
                sides[item] = ('AB' if reader == 'U08' else 'BA')[i % 2]
    for number, run in enumerate(order, 1):
        source = cases[run[0]]
        side = sides[run] if sides else rng.choice('AB')
        texts = {side: revisions[run], 'B' if side == 'A' else 'A': source['input']}
        yield run, side, dict(pair=number, section=source['section'], A=texts['A'], B=texts['B'])


def lint(text, required=(), academic=False, locale='en'):
    args = [sys.executable, str(LINT), '--locale', locale, '--modality', 'text',
            '--format', 'json', '--fail-on', 'never']
    if academic:
        args.append('--academic')
    for item in required:
        args.extend(['--require', item])
    proc = subprocess.run([*args, '-'], input=text + '\n', encoding='utf-8',
                          capture_output=True, check=True)
    return json.loads(proc.stdout)


def numbers(text):
    return Counter(re.findall(r'[−-]?\d+(?:,\d{3})*(?:\.\d+)?%?', text))


def replay_reviews(round_id, print_packet):
    """Reconstruct the anonymous note check, separate from the earlier preference votes."""
    reader, = READERS[round_id]
    if round_id in (6, 7):
        folder = Path('gaps' if round_id == 6 else 'prose')
        sources = json.loads((HERE.parent / 'evals/evals.json').read_text(encoding='utf-8'))['evals']
    else:
        folder = Path('claims')
        sources = read_rows(folder / 'cases.jsonl')
    cases = {c['id']: c for c in sources}
    rows = read_rows(folder / 'revisions.jsonl')
    expected = [(p, c) for p, ids in ASSIGNMENTS[round_id].items() for c in ids]
    if [(r['person'], r['id']) for r in rows] != expected:
        raise ValueError('Unexpected author or missing revision')
    random.Random(SEEDS[reader]).shuffle(rows)
    packet = []
    for i, row in enumerate(rows, 1):
        case = cases[row['id']]
        if round_id in (6, 7):
            item = dict(item=i, prompt=case['prompt'], output=row['output'])
        else:
            item = dict(item=i, section=case['section'], notes=case['notes'], text=row['output'])
        packet.append(json.dumps(item, ensure_ascii=False) + '\n')
    payload = ''.join(packet)
    if print_packet:
        print(payload, end='')
        return
    results = read_rows(folder / 'results.jsonl')
    digest = next(r['packet_sha256'] for r in results if r['person'] == reader)
    if hashlib.sha256(payload.encode()).hexdigest() != digest:
        raise ValueError(f'Packet differs from the one reviewed by {reader}')
    reviews = read_rows(folder / 'reviews.jsonl')
    if [(r['reader'], r['item']) for r in reviews] != [(reader, i) for i in range(1, len(rows) + 1)]:
        raise ValueError('Missing or mismatched reviews')
    if round_id in (6, 7):
        if round_id == 7:
            audit = json.loads((HERE / folder / 'cli.json').read_text(encoding='utf-8'))
            recorded = {r['id']: r for r in audit['hints']}
        for row, review in zip(rows, reviews):
            prompt = cases[row['id']]['prompt']
            draft = prompt.split('‘', 1)[1].split('’', 1)[0]
            case_id = row['id']
            if case_id in (21, 25, 28) and row['output'] != draft:
                raise ValueError(f'Control {case_id} changed')
            academic = round_id == 6 or case_id in (23, 26)
            locale = 'zh-TW' if row['person'] == 'U17' else 'en'
            original = lint(draft, academic=academic, locale=locale)
            if round_id == 7:
                rules = [f['rule_id'] for f in original['findings']]
                if rules != recorded[case_id]['after']:
                    print(f"Changed CLI hints for {case_id}: {recorded[case_id]['after']} -> {rules}")
            # The audit is feedback, not manuscript text.
            after = 'audit only'
            if case_id not in (18, 30):
                if round_id == 7 and numbers(row['output']) != numbers(draft):
                    raise ValueError(f'Changed a number in {case_id}')
                after = len(lint(row['output'], academic=academic, locale=locale)['findings'])
            print(review['item'], row['person'], case_id, 'lint', len(original['findings']),
                  '->', after, 'archived fit', review['fit'])
        if round_id == 7:
            check = json.loads((HERE / folder / 'recheck.json').read_text(encoding='utf-8'))
            i = check['review']['item']
            if (check['person'], check['id'], check['review']['reader']) != ('U17', 30, reader):
                raise ValueError('Unexpected follow-up on the audit')
            if not 1 <= i <= len(rows) or rows[i-1]['id'] != check['id'] or reviews[i-1]['fit']:
                raise ValueError('Follow-up does not correspond to the original failed audit')
            print('Non-blind follow-up on 30, archived fit', check['review']['fit'])
        print('Archived assessments only. No new reader was consulted.')
        return
    replay_claims(cases, rows, reviews)


def replay_claims(cases, rows, reviews):
    passed = checked = 0
    for row, review in zip(rows, reviews):
        case = cases[row['id']]
        author = row['person']
        if 'control' in case:
            variant = 'control'
        else:
            variant = 'strong' if (case['id'] in 'OQ') == (author == 'U10') else 'weak'
        before, after = case[variant], row['output']
        original = lint(before, academic=True)
        revised = lint(after, case['keep'], academic=True)
        missing = revised['required']['missing']
        checked += len(case['keep'])
        passed += len(revised['required']['passed'])
        print(review['item'], author, case['id'], variant, 'lint', len(original['findings']),
              '->', len(revised['findings']), 'fit', review['fit'], 'literal differences', missing)
        if numbers(before) != numbers(after) or (variant == 'control' and before != after):
            raise ValueError('Archived numbers or control changed')
    print(f'Protected literals: {passed}/{checked}. Review differences alongside the author notes.')
    check = json.loads((HERE / 'claims/recheck.json').read_text(encoding='utf-8'))
    case = cases[check['id']]
    if (check['person'], check['id']) != ('U10', 'R'):
        raise ValueError('Unexpected follow-up assignment')
    recheck = lint(check['output'], case['keep'], academic=True)
    if recheck['required']['missing'] or numbers(check['output']) != numbers(case['weak']):
        raise ValueError('Follow-up on R changed a protected value')
    print('Non-blind follow-up on R: all literals present.')
    print('These are archived assessments. No new reader was consulted.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--round', type=int, choices=ASSIGNMENTS, default=1)
    parser.add_argument('--tasks', choices=SEEDS, help='Print one anonymous packet and exit.')
    args = parser.parse_args()
    readers = READERS[args.round]
    if args.tasks and args.tasks not in readers:
        parser.error(f'Round {args.round} uses {readers}')
    if args.round in (4, 6, 7):
        return replay_reviews(args.round, args.tasks)
    originals = read_rows('cases.jsonl')
    folder = Path('retest') if args.round == 2 else Path('.')
    if args.round == 2:
        originals += read_rows(folder / 'new-cases.jsonl')
    cases = {row['id']: row for row in originals}
    if len(originals) != len(cases):
        raise ValueError('Duplicate case IDs')
    rows = read_rows(folder / 'revisions.jsonl')
    revisions = {r['id'] + '-' + r['person']: r['output'] for r in rows}
    runs = [c + '-' + p for p, ids in ASSIGNMENTS[args.round].items() for c in ids]
    if list(revisions) != runs or len(rows) != len(runs) or any(run[0] not in cases for run in runs):
        raise ValueError('Check assigned cases and revision order')
    if args.tasks:
        for _, _, pair in blind_pairs(cases, revisions, args.tasks):
            print(json.dumps(pair, ensure_ascii=False))
        return

    packets = {r['person']: r['packet_sha256'] for r in read_rows(folder / 'results.jsonl')
               if 'packet_sha256' in r}
    reviews = read_rows(folder / 'reviews.jsonl')
    votes = {(r['reader'], r['pair']): r['choice'] for r in reviews}
    if len(votes) != len(runs) * len(readers) or len(reviews) != len(votes):
        raise ValueError('Missing or duplicate votes')
    choices = {run: [] for run in runs}
    for reader in readers:
        digest = hashlib.sha256()
        for run, side, pair in blind_pairs(cases, revisions, reader):
            digest.update((json.dumps(pair, ensure_ascii=False) + '\n').encode())
            vote = votes[reader, pair['pair']]
            if vote not in ('A', 'B', 'tie'):
                raise ValueError(f'Invalid vote {vote}')
            choices[run].append('tie' if vote == 'tie' else 'edit' if vote == side else 'source')

        if digest.hexdigest() != packets[reader]:
            raise ValueError(f'Packet differs from the one judged by {reader}')

    print(f'run     lint    {readers[0]}    {readers[1]}    identical  literal/number differences')
    totals = Counter()
    failures = []
    passed = checked = 0
    for run, after in revisions.items():
        case = cases[run[0]]
        before = case['input']
        src = lint(before)
        result = lint(after, case['keep'])
        alerts = src['findings'], result['findings']
        missing = result['required']['missing']
        checked += len(case['keep'])
        passed += len(result['required']['passed'])
        lost, added = numbers(before) - numbers(after), numbers(after) - numbers(before)
        if lost or added:
            missing.append(f'lost={dict(lost)}, added={dict(added)}')
        if missing or (case.get('control') and before != after):
            failures.append(run)
        a, b = choices[run]
        print(f'{run}   {len(alerts[0])}->{len(alerts[1])}    {a:6} {b:6} {str(before==after):10} {missing}')
        group = 'control' if case.get('control') else 'repeat' if args.round == 1 and run[0] == 'J' else 'single'
        totals[group, a, b] += 1
    for key, count in sorted(totals.items()):
        print(*key, count)
    print(f'Protected literals: {passed}/{checked}')
    if failures:
        raise SystemExit(f'Check manual differences in {failures}')
    # A negative control: literal checks alone cannot catch swapped endpoints.
    delay = cases['J']
    swapped = delay['input'].replace('42 ms to 37 ms', '37 ms to 42 ms')
    if swapped == delay['input']:
        raise ValueError('Update the negative control to match case J')
    for text in [swapped, swapped.replace('42 ms', '42')]:
        print('Negative control:', text.split('.')[1], lint(text, delay['keep'])['required'])
    phrase = 'from 42 ms to 37 ms'
    if lint(swapped, [phrase])['required']['missing'] != [phrase]:
        raise ValueError('Reversed endpoints were accepted by the full-phrase check')
    print('Reversed endpoints caught with --require', repr(phrase))
    if args.round == 2:
        # The follow-up uses the same readers. Never pool it with the blind votes.
        check = json.loads((HERE / folder / 'recheck.json').read_text(encoding='utf-8'))
        case = cases[check['revision']['id']]
        output = check['revision']['output']
        if numbers(case['input']) != numbers(output) or any(s not in output for s in case['keep']):
            raise ValueError('M recheck changed protected values')
        print('Non-blind recheck:', [(r['reader'], r['addressed']) for r in check['reviews']])
    print('Check claim direction, attribution, uncertainty and residual filler separately.')


if __name__ == '__main__':
    main()
