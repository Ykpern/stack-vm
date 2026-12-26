"""Execute a portfolio of VM programs, compute instruction counts, report stack outcomes and safely classify bounded execution failures."""
from app import run as execute

def run(data):
    reports = []
    for program in data['programs']:
        source = program['source']
        count = sum((bool(line.split('#', 1)[0].strip()) and (not line.split('#', 1)[0].strip().endswith(':')) for line in source.splitlines()))
        try:
            stack = execute(source, data.get('max_steps', 100))
            reports.append({'id': program['id'], 'instructions': count, 'stack': stack, 'status': 'ok'})
        except (RuntimeError, ValueError, IndexError, KeyError, ZeroDivisionError) as exc:
            reports.append({'id': program['id'], 'instructions': count, 'status': 'error', 'reason': type(exc).__name__})
    return {'programs': reports, 'completed': sum((r['status'] == 'ok' for r in reports)), 'failed': sum((r['status'] == 'error' for r in reports))}
