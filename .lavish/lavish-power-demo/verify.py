#!/usr/bin/env python3
"""Measure the actual selected Lavish artifact through Chrome's local bridge."""
import argparse
import json
import re
import urllib.request
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--page', type=int, required=True)
parser.add_argument('--plain', action='store_true')
args = parser.parse_args()

def call(name, payload):
    request = urllib.request.Request('http://127.0.0.1:9224/call', data=json.dumps({'name': name, 'args': {'pageId': args.page, **payload}}).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=15) as response:
        result = json.load(response)
    if 'error' in result:
        raise RuntimeError(result['error'])
    return result['result']

snapshot = call('take_snapshot', {})
match = re.search(r'uid=(\S+) main(?:\n|$)', snapshot)
assert match, 'Demo main missing from selected page'
function = '''(main) => {
  const d=main.ownerDocument,w=d.defaultView,c=d.querySelector('#comparison');
  const results=[];
  for(const state of ['before','after']) {
    d.querySelector('button[data-state="'+state+'"]').click();
    const expected=state==='before'?'Permission check is bypassed':'Permission check comes first';
    const metrics={headlineSize:parseFloat(w.getComputedStyle(d.querySelector("h1")).fontSize),workflowHeight:d.querySelector(".workflow-figure").getBoundingClientRect().height,chatCue:!!d.querySelector(".chat-callout"),state,frame:[w.innerWidth,w.innerHeight],scroll:[d.documentElement.scrollWidth,d.documentElement.scrollHeight],footer:d.querySelector('footer').getBoundingClientRect().bottom,pressed:d.querySelector('button[data-state="'+state+'"]').getAttribute('aria-pressed'),risk:d.querySelector('#risk-title').textContent,animations:d.getAnimations().length,hiddenOverflow:[...d.querySelectorAll('main,main>*')].some(e=>['hidden','clip'].includes(w.getComputedStyle(e).overflowY)),horizontalOverflow:[...d.querySelectorAll('main *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.left<0||r.right>w.innerWidth+1)}).map(e=>e.id||e.tagName)};
    metrics.pass=metrics.headlineSize>=50&&metrics.workflowHeight>=260&&metrics.chatCue&&metrics.frame[0]===1620&&metrics.frame[1]===1024&&metrics.scroll[0]===1620&&metrics.scroll[1]===1024&&metrics.pressed==='true'&&metrics.risk===expected&&metrics.animations===0&&!metrics.hiddenOverflow&&metrics.horizontalOverflow.length===0;
    results.push(metrics);
  }
  d.querySelector('button[data-state="before"]').click();
  return results;
}'''
raw = call('evaluate_script', {'function': function, 'args': [match.group(1)]})
# MCP prints its JSON result after a Markdown result header.
start = raw.find('[\n')
if start < 0:
    start = raw.find('[{')
end = raw.rfind(']')
results = json.loads(raw[start:end + 1])
Path('.lavish/lavish-power-demo/measurements.json').write_text(json.dumps(results, indent=2) + '\n')
print(('' if args.plain else '📐 ') + json.dumps(results))
assert all(result['pass'] for result in results), 'Actual-frame layout or comparison check failed'
print(('' if args.plain else '✅ ') + 'Both real-frame comparison states pass.')
