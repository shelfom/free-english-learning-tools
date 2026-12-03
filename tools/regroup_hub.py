"""Regroup the tools hub into 雅思听力 / 阅读 / 写作 / 口语 / 词汇练习 with huge Chinese names (Shelfom 2026-12-03)."""
import re, sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()

# --- cards by their Open link
cards = {}
for m in re.finditer(r'      <article class="card">.*?      </article>\n', s, re.S):
    href = re.search(r'class="shot" href="([^"]+)"', m.group(0)).group(1)
    cards[href] = m.group(0)
K = lambda part: next(v for k, v in cards.items() if part in k)

NAMES = {  # key in href -> (new Chinese name, English name)
    'ielts-listening-paraphrase': ('雅思听力同义替换', 'IELTS Listening Paraphrase'),
    'ielts-reading-paraphrase': ('雅思阅读同义替换', 'IELTS Reading Paraphrase'),
    'sentence.turtlebayedu.com': ('英语长难句分析智能体', 'Long Sentence Analyzer'),
    'ielts-sentence-repair': ('雅思句子改错', 'IELTS Sentence Repair'),
    'ielts-writing-band-6-to-8': ('雅思句子美化', 'IELTS Writing · Band 6 to Band 8'),
    'ielts-writing-translation': ('雅思句子回译', 'IELTS Writing Translation · Write It Back'),
    'writing.turtlebayedu.com': ('雅思写作西游记', 'IELTS Writing West'),
    'speaking.turtlebayedu.com': ('雅思口语模考', 'IELTS Speaking Mock Test'),
    'awl-570-flashcards': ('学术词汇表闪卡', 'AWL 570 Flashcards'),
    'cambridge-ket-flashcards': ('剑桥KET闪卡', 'Cambridge KET Flashcards'),
    'cambridge-pet-flashcards': ('剑桥PET闪卡', 'Cambridge PET Flashcards'),
    'cambridge-fce-flashcards': ('剑桥FCE闪卡', 'Cambridge FCE Flashcards'),
}
def title(zh, en): return f'<span class="zh-name" lang="zh-CN">{zh}</span><span class="en-name">{en}</span>'
def card(key):
    c = K(key); zh, en = NAMES[key]
    return re.sub(r'<h3>.*?</h3>', f'<h3>{title(zh, en)}</h3>', c, count=1, flags=re.S)
assert len(cards) == 12, len(cards)

def section(id_, zh, en, blurb, keys, sub=None):
    out = [f'    <section class="group" id="{id_}">',
           '      <header class="group-head">',
           f'        <h2>{title(zh, en)}</h2>',
           f'        <p>{blurb}</p>',
           '      </header>']
    if sub:
        for szh, sen, skeys in sub:
            out += [f'      <h3 class="subhead">{title(szh, sen)}</h3>', '      <div class="grid">'] + [card(k).rstrip('\n') for k in skeys] + ['      </div>']
    else:
        out += ['      <div class="grid">'] + [card(k).rstrip('\n') for k in keys] + ['      </div>']
    out.append('    </section>')
    return '\n'.join(out) + '\n'

main = '  <main class="wrap">\n' + ''.join([
    section('listening', '雅思听力', 'IELTS Listening', 'Hear the same idea said in different words, the way the test says it.', ['ielts-listening-paraphrase']),
    section('reading', '雅思阅读', 'IELTS Reading', 'Spot paraphrases in real passages and untangle long sentences with MBA · Minus Before Add.', ['ielts-reading-paraphrase', 'sentence.turtlebayedu.com']),
    section('writing', '雅思写作', 'IELTS Writing', 'Repair, polish and rebuild sentences, then write whole essays.', ['ielts-sentence-repair', 'ielts-writing-band-6-to-8', 'ielts-writing-translation', 'writing.turtlebayedu.com']),
    section('speaking', '雅思口语', 'IELTS Speaking', 'Full speaking mock tests, three parts, timed like the real exam.', ['speaking.turtlebayedu.com']),
    section('vocabulary', '词汇练习', 'Vocabulary', 'Flashcards with pictures and real voices, from Cambridge KET to academic English.', None,
            sub=[('学术词汇表', 'Academic Word List', ['awl-570-flashcards']),
                 ('剑桥英语', 'Cambridge English', ['cambridge-ket-flashcards', 'cambridge-pet-flashcards', 'cambridge-fce-flashcards'])]),
]) + '  </main>\n'

# --- how-it-works block, kept, after the categories, with the new names
how = re.search(r'  <section class="howto" id="how-it-works">.*?\n  </section>\n', s, re.S).group(0)
for key, (zh, en) in NAMES.items():
    how = re.sub(r'<h3>[^<]*<span lang="zh-CN">[^<]*</span></h3>(\s*<a class="btn ghost" href="[^"]*%s)' % re.escape(key), f'<h3>{title(zh, en)}</h3>\\1', how)
how = how.replace('雅思写作 6 分升 8 分 图解', '雅思句子美化 图解')
how = how.replace('<h2>How they work <span lang="zh-CN">图解</span></h2>', f'<h2>{title("图解", "How they work")}</h2>')

# replace everything from the first <main> to the end of the last </main>
a = s.index('  <main class="wrap">'); b = s.rindex('  </main>\n') + len('  </main>\n')
s = s[:a] + main + '\n' + how + s[b:]

# teachers: drop the self-host corrector box
s = re.sub(r'\s*<div class="selfhost">.*?</div>\n', '\n', s, flags=re.S)
s = s.replace('.teachers .wrap { display: grid; grid-template-columns: 1.2fr 1fr;', '.teachers .wrap { display: grid; grid-template-columns: minmax(0, 760px);')

# nav
s = re.sub(r'<nav class="jump" aria-label="Sections">.*?</nav>',
    '<nav class="jump" aria-label="Sections"><a href="#listening">雅思听力</a><a href="#reading">雅思阅读</a><a href="#writing">雅思写作</a><a href="#speaking">雅思口语</a><a href="#vocabulary">词汇练习</a><a href="#how-it-works">图解</a><a href="#teachers">For teachers</a></nav>', s, flags=re.S)

# styles: huge Chinese names above the English
css = '''
  .zh-name { display: block; }
  .en-name { display: block; }
  .group-head h2 .zh-name { font-size: clamp(52px, 8.5vw, 104px); line-height: 1.02; letter-spacing: .02em; font-weight: 900; color: var(--indigo); margin: 0; }
  .group-head h2 .en-name { font-size: clamp(18px, 2vw, 24px); letter-spacing: .01em; font-weight: 700; color: var(--muted); margin: 10px 0 0 4px; }
  h3.subhead { margin: 44px 0 20px; }
  h3.subhead .zh-name { font-size: clamp(34px, 4.6vw, 52px); line-height: 1.1; font-weight: 900; color: var(--ink); letter-spacing: .02em; }
  h3.subhead .en-name { font-size: 17px; font-weight: 700; color: var(--muted); margin-top: 4px; white-space: normal; }
  .body h3 { margin: 0 0 12px; }
  .body h3 .zh-name, .strip-head h3 .zh-name { font-size: clamp(30px, 3.2vw, 40px); line-height: 1.12; font-weight: 900; color: var(--indigo); letter-spacing: .02em; }
  .body h3 .en-name, .strip-head h3 .en-name { font-size: 16px; font-weight: 600; color: var(--muted); margin-top: 4px; white-space: normal; }
  nav.jump a { font-size: 16px; }
'''
s = s.replace('  .howto {', css.lstrip('\n') + '  .howto {', 1)
s = s.replace('    .group-head h2 span', '    .group-head h2 .en-name') if '    .group-head h2 span' in s else s
open(P, 'w', encoding='utf-8').write(s)
print('ok')
