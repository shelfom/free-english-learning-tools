"""Move each site's 图解 cards next to the site card they explain (Shelfom 2026-12-03).
python3 tools/pair_howto.py index.html"""
import re, sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
how = re.search(r'\n  <section class="howto" id="how-it-works">.*?\n  </section>\n', s, re.S)
assert how, 'howto section missing (already paired?)'
strips = {}
for m in re.finditer(r'<div class="strip" lang="zh-CN">(.*?)</div>', how.group(0), re.S):
    key = re.search(r'assets/cards/([^/]+)/', m.group(1)).group(1)
    strips[key] = re.findall(r'<a href="[^"]+"><img [^>]+></a>', m.group(1))
s = s.replace(how.group(0), '\n')
for key, thumbs in strips.items():
    m = re.search(r'      <article class="card">\s*<a class="shot" href="(https://tools\.turtlebayedu\.com/%s/)".*?      </article>\n' % re.escape(key), s, re.S)
    assert m, key
    url = m.group(1)
    zh = re.search(r'<span class="zh-name" lang="zh-CN">([^<]+)</span>', m.group(0)).group(1)
    tiles = ''.join(re.sub(r' alt="[^"]*"', f' alt="{zh} 图解 {i + 1}/5"', t) for i, t in enumerate(thumbs))
    panel = (f'        <aside class="howto-panel" aria-label="{zh} 图解">\n'
             f'          <p class="howto-head"><b lang="zh-CN">图解</b><span lang="zh-CN">五张卡片，看懂{zh}</span></p>\n'
             f'          <div class="howto-grid" lang="zh-CN">{tiles}'
             f'<a class="howto-go" href="{url}"><b lang="zh-CN">打开网站</b><span>Open the website →</span></a></div>\n'
             f'        </aside>\n')
    card = m.group(0).replace('      <article class="card">', '        <article class="card">', 1)
    s = s.replace(m.group(0), f'      <div class="feature">\n{card}{panel}      </div>\n')
# nav: no separate 图解 section any more
s = s.replace('<a href="#how-it-works">图解</a>', '')
css = '''
  .feature { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 32px; align-items: start; }
  .howto-panel { background: var(--mist); border: 1px solid var(--line); border-radius: 16px; padding: 22px 22px 24px; }
  .howto-head { display: flex; align-items: baseline; gap: 14px; margin: 0 0 16px; }
  .howto-head b { font-size: clamp(30px, 3.2vw, 40px); line-height: 1; font-weight: 900; color: var(--indigo); letter-spacing: .04em; }
  .howto-head span { font-size: 17px; font-weight: 700; color: var(--ink); }
  .howto-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
  .howto-grid > a { display: block; border-radius: 10px; overflow: hidden; border: 1px solid var(--line); transition: transform .15s ease, box-shadow .15s ease; }
  .howto-grid > a:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(20, 30, 120, .18); }
  .howto-grid img { display: block; width: 100%; height: auto; aspect-ratio: 3 / 4; object-fit: cover; }
  .howto-go { aspect-ratio: 3 / 4; background: var(--indigo); color: var(--cyan); text-decoration: none; display: flex !important; flex-direction: column; align-items: center; justify-content: center; gap: 10px; text-align: center; padding: 10px; }
  .howto-go b { font-size: clamp(22px, 2.4vw, 32px); font-weight: 900; letter-spacing: .06em; }
  .howto-go span { font-size: 13px; font-weight: 700; color: var(--paper); }
  @media (max-width: 860px) { .feature { grid-template-columns: 1fr; gap: 16px; } .howto-panel { padding: 16px; } }
'''
s = s.replace('  .teachers {', css.lstrip('\n') + '  .teachers {', 1)
open(P, 'w', encoding='utf-8').write(s)
print('paired', ', '.join(strips))
