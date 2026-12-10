"""Question order is shuffled per session (answer slots follow a fixed cycle in source order), and every question is still asked once."""
import json, os
from playwright.sync_api import sync_playwright

EX = json.load(open('content/claude-dev/exams.json'))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("""HTMLMediaElement.prototype.play=function(){return Promise.resolve()};HTMLMediaElement.prototype.pause=function(){};
      localStorage.setItem('drill-mode', 'touch');""")
    pg.goto('file://' + os.path.abspath('public/claude-dev/drill.html'))
    orders = []
    for _ in range(3):
        pg.click('#exam-set1')
        pg.wait_for_function("typeof queue !== 'undefined' && queue.length > 0")
        orders.append(pg.evaluate("queue.map(i => QS[i].id)"))
        pg.evaluate("endSession('quit')") if pg.evaluate("typeof endSession === 'function'") else None
        pg.goto('file://' + os.path.abspath('public/claude-dev/drill.html'))
    want = sorted(EX['set1']['questions'])
    print('first ids per run:', [o[:3] for o in orders])
    assert all(sorted(o) == want for o in orders), 'every question asked exactly once'
    assert len({tuple(o) for o in orders}) > 1, 'order differs between sessions'
    assert any(o != EX['set1']['questions'] for o in orders), 'not the source order'
    assert errs == [], errs
    b.close()
print('order tests passed')
