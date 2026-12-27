"""R5511 helpers for aliprandis1473 (draft reading of cart. 1598 no. 37).

  python r5511_tools.py side       print decode and frozen read side by side (r5511_side.txt)
  python r5511_tools.py k2         write r5511_k2_decode.txt: prabal-rje's key with AG=h, AY=null, AX=q, AP AP (and AP) = p
  python r5511_tools.py check      count plain words of r5511_reading_draft.md against the K2 decode, and check that
                                   every plain word stands in the decode, in order

Reads prabal-rje's files in ../sforza1598/outside_prabal-rje_2026-11-19/ (transcription/R5511_p1_signs.txt,
key/R5511_p1_key.tsv, key/R5511_p1_decode.txt, key/R5511_p1_frozen-read.txt). MIT licence; chikchikchak; written
with Claude Code (Anthropic).
"""
import re, sys, pathlib
here = pathlib.Path(__file__).parent
P = here.parent / 'sforza1598' / 'outside_prabal-rje_2026-11-19'
K2 = {'AG': 'h', 'AY': '', 'AX': 'q', 'AP': 'p'}

def rows(path):
    out = []
    for l in open(path, encoding='utf8'):
        if l.startswith('C'):
            lab, *t = l.split(); out.append((lab, t))
    return out

def frozen():
    return list(''.join(l.strip() for l in open(P / 'key/R5511_p1_frozen-read.txt', encoding='utf8') if not l.startswith('#')))

def key(changes=None):
    K = {}
    for l in open(P / 'key/R5511_p1_key.tsv', encoding='utf8'):
        p = l.rstrip('\n').split('\t')
        if len(p) > 2 and p[0] != 'label': K[p[0]] = p[2]
    K.update(changes or {}); return K

def side():
    F = frozen(); k = 0; out = []
    for lab, t in rows(P / 'key/R5511_p1_decode.txt'):
        a = b = m = ''
        for x in t:
            if x == '[?]': a += '_'; b += '_'; m += ' '; continue
            f = F[k]; k += 1; a += x; b += f; m += ' ' if x == f else '^'
        out += [f'{lab} {a}', f'    {b}', f'    {m.rstrip()}']
    assert k == len(F), 'decode and frozen read do not line up'
    print('\n'.join(out))

def k2():
    K = key(K2); out = []
    for lab, t in rows(P / 'transcription/R5511_p1_signs.txt'):
        v, i = [], 0
        while i < len(t):                      # AP AP is one p (KubaFracek); a lone AP is p too
            x = t[i]
            if x == 'AP' and i + 1 < len(t) and t[i + 1] == 'AP': v.append('p'); i += 2; continue
            v.append('[?]' if x == '?' else (K[x] or '·')); i += 1
        out.append(lab + ' ' + ' '.join(v))
    (here / 'r5511_k2_decode.txt').write_text('# R5511 decoded with K2 (prabal-rje key; AG=h, AY=null shown as ·, AX=q, AP AP and AP = p). Made by r5511_tools.py k2.\n'
                                              + '\n'.join(out) + '\n', encoding='utf8', newline='\n')

def check():
    D = {lab: ''.join('_' if x == '[?]' else ('' if x == '·' else x) for x in t) for lab, t in rows(here / 'r5511_k2_decode.txt')}
    tot = plain = 0; bad = 0
    for l in open(here / 'r5511_reading_draft.md', encoding='utf8'):
        m = re.match(r'(C\d\d) (.*)\|', l)
        if not m: continue
        lab, body = m.groups(); row = D[lab]; pos = 0
        for t in re.findall(r"\{[^}]*\}|\[[^\]]*\]|[^\s{}\[\],.;:!?|]+", body):
            if t.startswith('['):
                n = re.search(r'\.\.\. (\d+)', t); tot += int(n.group(1)) if n else 1; continue
            tot += 1
            if t.startswith('{'): continue
            w = t.replace("'", '').lower(); i = row.find(w, pos)
            if i < 0: print(lab, 'plain word not in the K2 decode:', t); bad += 1
            else: plain += 1; pos = i + len(w)
    print(f'R5511: {plain} of {tot} word slots plain under K2 ({plain/tot:.1%}); {bad} errors')
    return bad == 0

if __name__ == '__main__':
    {'side': side, 'k2': k2, 'check': check}[sys.argv[1]]()
