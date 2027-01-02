"""Validate the recorded admission decisions against the current local catalog."""

import copy
import datetime
import json
import math
import re
import runpy
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN_BASE = '8662fa3c30da549fbdb20b8477c80e015e7d5236'
BENCHMARK = runpy.run_path(str(ROOT / 'scripts/trim-benchmark'))
TRIGGER = runpy.run_path(str(ROOT / 'scripts/trigger-eval'))
RULE = 'Before adding a skill or an AGENTS.md rule, run the `skill-audit` gate. Add it only on PASS, and record the verdict. Adding or removing a skill updates `vetted-skills.md` in the same commit.'


def admission_errors(entries, root=ROOT):
    errors = []
    if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
        return ['entries must be a list of candidate records']
    catalog = BENCHMARK['collect'](root)['skills']
    selection = TRIGGER['default_selection'](root)
    cases = {case['id']: case for case in TRIGGER['load_cases'](selection['cases'])}
    budgets = json.loads((root / 'benchmarks/trim/BUDGETS.json').read_text())
    reference = root / 'dot_agents/skills/skill-audit/references/vetted-skills.md'
    precedent_ids = set(re.findall(r'(?:existing|pr-\d+):[a-z0-9-]+', reference.read_text())) if reference.is_file() else set()
    names = set()
    reviewed = set()
    for entry in entries:
        name = entry.get('name', '')
        if not name or name in names:
            errors.append(f'{name}: missing or duplicate candidate')
        names.add(name)
        try:
            datetime.date.fromisoformat(entry['date'])
        except (KeyError, ValueError, TypeError):
            errors.append(f'{name}: invalid date')
        if entry.get('verdict') not in ('PASS', 'DENY'):
            errors.append(f'{name}: invalid verdict')
        fields = ('value', 'uniqueness', 'description_bytes', 'body_bytes',
                  'description_tokens', 'body_tokens', 'weighted_cost', 'score')
        if any(isinstance(entry.get(key), bool) or not isinstance(entry.get(key), (int, float))
               or not math.isfinite(entry[key]) or entry[key] < 0 for key in fields):
            errors.append(f'{name}: invalid numeric fields')
            continue
        if entry['value'] > 5 or entry['uniqueness'] > 2:
            errors.append(f'{name}: rubric range exceeded')
        cost = entry['description_bytes'] / 4 + entry['body_bytes'] / 40
        score = (2 * entry['value'] + entry['uniqueness']) / (cost / 100) if cost else 0
        expected = {'description_tokens': entry['description_bytes'] / 4,
                    'body_tokens': entry['body_bytes'] / 4,
                    'weighted_cost': cost, 'score': score}
        if any(not math.isclose(entry[key], value, abs_tol=0.00001) for key, value in expected.items()):
            errors.append(f'{name}: cost or score calculation disagrees')
        for key in ('evidence', 'distinct', 'privacy_scope'):
            if not isinstance(entry.get(key), str) or len(entry[key].strip()) < 20:
                errors.append(f'{name}: missing substantive {key}')
        precedents = entry.get('precedents', [])
        if not isinstance(precedents, list) or not 2 <= len(precedents) <= 3 or len(set(precedents)) != len(precedents):
            errors.append(f'{name}: cite 2-3 distinct calibration precedents')
        elif not set(precedents) <= precedent_ids:
            errors.append(f'{name}: calibration precedent absent from reference')
        for key in ('budget_reference', 'privacy_reference') if entry.get('verdict') == 'PASS' else ():
            reference = entry.get(key, '').split('#', 1)[0]
            if not reference or not (root / reference).is_file():
                errors.append(f'{name}: missing {key}')
        if entry.get('verdict') == 'DENY':
            if not entry.get('reason') or not entry.get('would_change'):
                errors.append(f'{name}: DENY requires reason and change condition')
            if entry.get('cost_basis') != 'supplied estimate; source not inspected':
                errors.append(f'{name}: uninspected cost must be labelled')
            continue
        reviewed.add(name)
        if entry.get('kind') not in ('skill', 'rule') or entry.get('cost_basis') != 'measured UTF-8 bytes/4':
            errors.append(f'{name}: PASS requires measured kind and cost')
        cutoff = entry['value'] >= 2 and entry['uniqueness'] >= 1 and score >= 1
        if not cutoff and not (name == 'last30days' and entry.get('exception') == 'explicit user-approved KEEP below cutoff'):
            errors.append(f'{name}: below admission cutoff without approved exception')
        expected_label = name if entry.get('kind') == 'skill' else 'skill-audit'
        if not entry.get('case_ids') or any(case_id not in cases or expected_label not in cases[case_id]['expected'] for case_id in entry['case_ids']):
            errors.append(f'{name}: missing candidate trigger case')
        if entry.get('trigger_first') is not True or entry.get('size_budget') != 'PASS':
            errors.append(f'{name}: missing trigger or size approval')
        expected_nonregression = ('overnight-before.json + overnight-previous46.json; lexical proxy only'
                                  if name == 'hallmark'
                                  else 'intake-baseline.json; lexical proxy only')
        if entry.get('nonregression') != expected_nonregression:
            errors.append(f'{name}: missing nonregression evidence')
        if entry.get('kind') == 'skill':
            path = f'dot_agents/skills/{name}/SKILL.md'
            if path not in catalog:
                errors.append(f'{name}: admitted local source absent')
                continue
            measured = catalog[path]
            if entry['description_bytes'] != measured['description']['bytes'] or entry['body_bytes'] != measured['body']['bytes']:
                errors.append(f'{name}: costs stale against current source')
            exceptions = budgets['exceptions'].get(path, {})
            if measured['file']['lines'] > exceptions.get('lines', budgets['limits']['skill_lines']) or measured['description']['bytes'] > exceptions.get('description_bytes', budgets['limits']['description_bytes']):
                errors.append(f'{name}: size budget exceeded')
        elif name in ('brightwick-preview-rule', 'brightwick-family-rule', 'game-readme-rule', 'version-changelog-rule', 'open-asset-rule', 'brightwick-direction-rule', 'brightwick-live-rule', 'vercel-preview-rule', 'bullet-live-rule', 'vercel-default-rule'):
            prefix = {
                'brightwick-preview-rule': '- For each tested, playable Brightwick',
                'brightwick-family-rule': '- For every Brightwick activity,',
                'game-readme-rule': '- For games, make README.md',
                'version-changelog-rule': '- For every version bump,',
                'open-asset-rule': '- Before creating assets',
                'brightwick-direction-rule': '- For Brightwick, draw inspiration',
                'vercel-preview-rule': '- For Vercel projects,',
                'brightwick-live-rule': '- Deploy every Brightwick',
                'bullet-live-rule': '- Deploy every Bullet',
                'vercel-default-rule': '- When a project specifies a configured Vercel target,',
            }[name]
            rule = next((line for line in (root / 'AGENTS.md').read_text().splitlines()
                         if line.startswith(prefix)), '')
            if not rule or entry['description_bytes'] != len(rule.encode()) or entry['body_bytes'] != 0:
                errors.append(f'{name}: missing rule or stale cost')
        elif name == 'lean-admission-rule':
            if entry['description_bytes'] != len(RULE.encode()) or entry['body_bytes'] != 0:
                errors.append(f'{name}: always-loaded rule cost disagrees')
        else:
            errors.append(f'{name}: unrecognized standing-rule candidate')
    for path in (root / 'dot_agents/skills').rglob('SKILL.md'):
        if path.parent.name in reviewed:
            continue
        text = path.read_text()
        header = text.split('---', 2)[1] if text.startswith('---\n') else ''
        target = re.search(r'^alias_of:\s*([^\n]+)', header, re.M)
        description, body = BENCHMARK['description_and_body'](text)
        if (target and target.group(1).strip() in reviewed
                and len(body.encode()) <= 600
                and target.group(1).strip() in description
                and f'(../{target.group(1).strip()}/SKILL.md)' in text):
            continue
        errors.append(f'{path.relative_to(root)}: no PASS admission')
    return errors


class SkillAdmissionsTest(unittest.TestCase):
    def ledger(self):
        path = ROOT / 'docs/skill-admissions.md'
        self.assertTrue(path.is_file(), 'admission ledger not implemented')
        blocks = re.findall(r'```json\n(.*?)\n```', path.read_text(), re.S)
        self.assertEqual(len(blocks), 1, 'ledger requires one structured JSON block')
        data = json.loads(blocks[0])
        self.assertEqual(data['schema_version'], 1)
        self.assertLessEqual(len(path.read_bytes()), 20000)
        self.assertEqual(set(data['checks']), {'public', 'intake', 'uninspected'})
        current_main_path = ROOT / 'docs/skill-admissions-current-main.json'
        current_main = None
        if current_main_path.is_file():
            current_main = json.loads(current_main_path.read_text())
            self.assertEqual(current_main['schema_version'], 1)
            self.assertLessEqual(len(current_main_path.read_bytes()), 20000)
        self.assertTrue(all(entry.get('checks') in data['checks'] for entry in data['entries']))
        entries = [{**data['checks'][entry['checks']], 'kind': 'skill', **entry}
                   for entry in data['entries']]
        if current_main_path.is_file():
            entries.extend({**data['checks'][entry['checks']], 'kind': 'skill', **entry}
                           for entry in current_main['entries'])
        shards = ROOT / 'docs/skill-admissions-shards'
        if shards.is_dir():
            for shard in sorted(shards.glob('*.json')):
                payload = json.loads(shard.read_text())
                self.assertEqual(payload['schema_version'], 1, f'{shard.name}: schema')
                self.assertLessEqual(len(shard.read_bytes()), 20000, f'{shard.name}: size cap')
                self.assertTrue(all(entry.get('checks') in data['checks'] for entry in payload['entries']),
                                f'{shard.name}: unknown check label')
                entries.extend({**data['checks'][entry['checks']], 'kind': 'skill', **entry}
                               for entry in payload['entries'])
        return entries

    def test_every_local_skill_has_current_measured_pass(self):
        self.assertEqual(admission_errors(self.ledger()), [])

    def test_gate_rejects_missing_pass_fabricated_cost_and_missing_case(self):
        entries = self.ledger()
        self.assertTrue(any('no PASS admission' in error for error in admission_errors(entries[1:])))
        for key, value, message in (('score', 999, 'calculation'),
                                    ('description_bytes', True, 'numeric'),
                                    ('case_ids', ['not-a-case'], 'trigger case'),
                                    ('size_budget', 'not checked', 'size approval'),
                                    ('value', 0, 'calculation'),
                                    ('precedents', [], 'precedents'),
                                    ('verdict', 'MAYBE', 'invalid verdict'),
                                    ('privacy_reference', 'missing.md', 'privacy_reference')):
            with self.subTest(key=key):
                changed = copy.deepcopy(entries)
                changed[0][key] = value
                self.assertTrue(any(message in error for error in admission_errors(changed)))
        for malformed in (None, {}, [None]):
            self.assertTrue(admission_errors(malformed))

    def test_rejected_pr_sources_remain_denied_and_exceptions_are_honest(self):
        entries = {entry['name']: entry for entry in self.ledger()}
        rejected = ('motion-prompt', 'huashu-art-motion', 'anthropic-frontend-design',
                    'ui-ux-pro-max', 'stitch-design-md', 'canvas-ui', 'caveman')
        for name in rejected:
            self.assertEqual(entries[name]['verdict'], 'DENY')
            self.assertTrue(entries[name]['would_change'])
        self.assertLess(entries['last30days']['score'], 1)
        self.assertEqual(entries['last30days']['exception'], 'explicit user-approved KEEP below cutoff')
        self.assertEqual(entries['skill-audit']['exception'], 'explicitly user-required gate and technique log')

    def test_numeric_cutoff_cannot_be_replaced_with_a_high_ratio(self):
        entries = self.ledger()
        entries[0]['value'] = 1
        entries[0]['score'] = (2 + entries[0]['uniqueness']) / (entries[0]['weighted_cost'] / 100)
        self.assertTrue(any('below admission cutoff' in error for error in admission_errors(entries)))

    def test_router_rule_and_lean_size(self):
        source = (ROOT / 'dot_codex/AGENTS.md').read_text()
        self.assertEqual(source.count('skill-audit'), 1)
        self.assertIn(RULE, source.splitlines())
        self.assertIn('- For games, make README.md a beginner’s guide. Introduce the game, give a brief story overview and explain core mechanics before setup. Update it on every minor or major version bump.', source.splitlines())
        self.assertEqual(next(e for e in self.ledger() if e['name'] == 'game-readme-rule')['verdict'], 'PASS')
        self.assertEqual(next(e for e in self.ledger() if e['name'] == 'brightwick-live-rule')['verdict'], 'PASS')
        self.assertIn('- When a project specifies a configured Vercel target, deploy there by default and verify the live build.', source.splitlines())
        self.assertIn('- Before creating assets, check [OpenVFX](https://openvfx.ai/zh/assets/). Check open-source textures and 3D models, plus [Quixel Megascans](https://www.fab.com/sellers/Quixel%20Megascans) for models. Verify licenses and fit.', source.splitlines())
        self.assertEqual(next(e for e in self.ledger() if e['name'] == 'open-asset-rule')['verdict'], 'PASS')
        self.assertIn('- For Brightwick, draw inspiration from Animal Crossing, Stardew Valley, Disney Dreamlight Valley, Heartopia, Petit Planet, My Time at Sandrock, Story of Seasons, and Hogwarts Legacy. Keep Brightwick’s characters, art, music and world original.', source.splitlines())
        self.assertEqual(next(e for e in self.ledger() if e['name'] == 'brightwick-direction-rule')['verdict'], 'PASS')
        self.assertIn('- For Vercel projects, push each working feature to its branch, even off main. Subagents do this too. Verify the preview matches the pushed commit.', source.splitlines())
        self.assertEqual(next(e for e in self.ledger() if e['name'] == 'vercel-preview-rule')['verdict'], 'PASS')
        self.assertIn('AGENTS branch-push rule', (ROOT / 'dot_agents/skills/xqc-swarm/SKILL.md').read_text())
        self.assertIn('- For each tested, playable Brightwick build, post what to try and verified PC, Wi-Fi and Tailscale links to the Discord channel in `~/.local/share/brightwick/update-channel`. Never post access codes.', source.splitlines())
        self.assertIn('- Deploy every Brightwick fix to https://brightwick-hp.vercel.app/ and verify the live build. For every tested Brightwick version update, including patch, minor and major releases, merge to main, push the branch and version tag, deploy and verify the tagged build at https://bloodstack.dev/brightwick/.', source.splitlines())
        self.assertIn('- Deploy every Bullet change to https://bloodstack.dev/bullet/ and verify the live build.', source.splitlines())
        self.assertRegex(source, r'For every version bump,.*patch.*changelog.*same commit')
        self.assertEqual(next(e for e in self.ledger() if e['name'] == 'version-changelog-rule')['verdict'], 'PASS')
        self.assertEqual(next(entry for entry in self.ledger() if entry['name'] == 'lean-admission-rule')['verdict'], 'PASS')
        lean = (ROOT / 'dot_agents/skills/skill-audit/SKILL.md').read_text()
        description, body = BENCHMARK['description_and_body'](lean)
        self.assertLessEqual(len(description.encode()), 120)
        self.assertLessEqual(len(body.splitlines()), 300)

    def test_frozen_admission_cases_cover_all_local_skills_without_claiming_model_accuracy(self):
        cases_path, baseline_path = self.active_paths()
        cases = TRIGGER['load_cases'](cases_path)
        baseline = json.loads(baseline_path.read_text())
        frozen_survivors = TRIGGER['load_cases'](ROOT / 'benchmarks/trim/deslop-survivor-cases.yaml')
        self.assertEqual(len(frozen_survivors), 51)
        self.assertEqual(cases[:len(frozen_survivors)], frozen_survivors)
        frozen_github_vercel = TRIGGER['load_cases'](ROOT / 'benchmarks/trim/github-vercel-cases.yaml')
        self.assertEqual(cases[:len(frozen_github_vercel)], frozen_github_vercel)
        frozen_coordinated = TRIGGER['load_cases'](ROOT / 'benchmarks/trim/coordinated-plan-cases.yaml')
        self.assertEqual([case['id'] for case in frozen_coordinated[len(frozen_github_vercel):]],
                         ['dot-firstmate-coordinated-plan', 'plan-only-no-coordinator'])
        self.assertEqual(cases[:len(frozen_coordinated)], frozen_coordinated)
        self.assertEqual([case['id'] for case in cases[len(frozen_coordinated):]],
                         ['swarm-lint', 'swarm-slash-audit', 'swarm-slash-xqc', 'swarm-none-paper', 'swarm-none-pasted', 'swarm-subagents', 'cli-output-script', 'web-handoff-prompt', 'discord-output-alert', 'reusable-script-cli', 'cli-output-tui', 'plan-worker-repo', 'gh-prior-repos-search', 'discord-msg-friends', 'work-done-summary', 'handoff-sa-run', 'user-doc-feature', 'recap-session-status', 'plan-metaprompt-paste', 'img-gen-handoff', 'vocab-suggestions-plan',
                          'tailscale-preview-phone', 'malicious-skill-check-vet', 'tui-dashboard',
                          'dark-theme-artifact', 'systemd-service-live', 'orch-eco-swarm', 'blood-rewrite-port', 'login-rescue-ubuntu',
                          'web-fps-auto-quality', 'gauntlet-climb', 'gauntlet-default', 'gauntlet-eval',
                          'blood-cli-flag-contract', 'blood-tui-frame', 'blood-gui-patch', 'blood-web-wasm',
                          'blood-publish-surfaces', 'blood-taste-voice', 'blood-ux-tokens', 'blood-shot-film',
                          'blood-heroui-choice', 'twitter-docs-capture', 'game-feel-systems',
                          'game-visual-fidelity-pass', 'sound-create-beat'])
        self.assertEqual(baseline['exact_matches'], 91)
        self.assertTrue(any(not case['expected'] for case in cases))
        self.assertTrue(any(len(case['expected']) > 1 for case in cases))
        catalog = TRIGGER['load_catalog'](ROOT)
        self.assertEqual({name for case in cases for name in case['expected']}, set(catalog))
        self.assertEqual(TRIGGER['gate_errors'](TRIGGER['evaluate'](catalog, cases), baseline), [])
        self.assertIn('not model triggering', baseline['method'])

    def test_new_skill_admissions_preserve_history_and_approved_consolidation(self):
        entries = {entry['name']: entry for entry in self.ledger()}
        current_main = json.loads((ROOT / 'docs/skill-admissions-current-main.json').read_text())
        ai_ux = next(entry for entry in current_main['retired'] if entry['name'] == 'ai-ux-deslop')
        self.assertNotIn('ai-ux-deslop', entries)
        self.assertEqual(ai_ux['verdict'], 'DENY')
        self.assertEqual(ai_ux['retained'], 'explicit overnight no-delete rule')
        self.assertEqual(ai_ux['source_ref'], MAIN_BASE)
        self.assertEqual(ai_ux['cost_basis'], 'measured UTF-8 bytes/4')
        self.assertEqual(ai_ux['status'], 'MERGED')
        self.assertEqual(ai_ux['survivor'], 'frontend-design')
        self.assertEqual(ai_ux['consolidation_date'], '2026-11-01')
        self.assertTrue(ai_ux['authorization'])
        archived = json.loads(subprocess.check_output(
            ['git', 'show', '978696a:docs/skill-admissions-current-main.json'], cwd=ROOT, text=True))
        prior = next(entry for entry in archived['entries'] if entry['name'] == 'ai-ux-deslop')
        for key, value in prior.items():
            self.assertEqual(ai_ux[key], value)
        original_cases = TRIGGER['load_cases'](ROOT / 'benchmarks/trim/overnight-cases.yaml')
        cases = {case['id']: case for case in original_cases}
        self.assertTrue(all('ai-ux-deslop' in cases[case_id]['expected'] for case_id in ai_ux['case_ids']))
        hallmark = entries['hallmark']
        self.assertEqual(hallmark['verdict'], 'PASS')
        self.assertEqual(hallmark['cost_basis'], 'measured UTF-8 bytes/4')
        self.assertTrue(hallmark['case_ids'])
        cases_path, _ = self.active_paths()
        active_cases = {case['id']: case for case in TRIGGER['load_cases'](cases_path)}
        self.assertTrue(all('hallmark' in active_cases[case_id]['expected'] for case_id in hallmark['case_ids']))

    def active_paths(self):
        selection = json.loads((ROOT / 'benchmarks/trim/trigger-active.json').read_text())
        return ROOT / selection['cases'], ROOT / selection['baseline']


if __name__ == '__main__':
    unittest.main()
