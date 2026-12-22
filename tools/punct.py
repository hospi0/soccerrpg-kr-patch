# -*- coding: utf-8 -*-
"""부호 뒤 공백 삭제(하스피 전역 규칙). 지운 자리는 줄바꿈 가능 표시 \\x01 로 남길 수 있다."""
import re
P=',.!?:;)]"\'~、。，．！？：；）］｝」』】〉》”’…‥・·～〜♪♥'
_r=re.compile('(['+re.escape(P)+'])[ \u3000](?![ \u3000])')
def squeeze(t,mark=''):
    o=''.join(x if x.startswith('{') else _r.sub(lambda m:m[1]+mark,x) for x in re.split(r'(\{\w+\})',t))
    return re.sub(' (?=…)','',o)
def bad(t): return _r.search(t)
