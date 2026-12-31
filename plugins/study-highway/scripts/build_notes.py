#!/usr/bin/env python3
"""강의자료 하나의 보충본과 퀴즈 HTML을 만든다.

사용: build_notes.py NOTES_DIR --kind notes|quiz --out OUT.html
      build_notes.py NOTES_DIR --check

NOTES_DIR는 <과목 폴더>/.study-highway/notes/<id>/ 이다. 안에 다음 파일을 둔다.

meta.json
{
  "source": "3주차/원본.pptx",
  "week": "3주차",
  "topic": "주제",
  "title": "보충본 제목(2~4단어)",
  "quiz_title": "퀴즈 제목(2~4단어)",
  "lead": "이 강의가 다루는 내용 요약 문단",
  "goal": "주차 목표: 이 강의 전체가 답하는 질문(선택)",
  "sections": [{"id": "A", "title": "소목표 이름", "from": 1, "to": 7,
                "question": "이 부분이 답하는 질문", "conclusion": "이 부분의 결론"}, ...],
  "prereq": ["먼저 알아야 할 내용", ...],
  "formulas": [{"name": "이름", "expr": "식", "note": "뜻"}, ...],
  "unverified": ["21장: 수식이 개체라 텍스트로 추출되지 않음", ...],
  "transcript": "강의 영상 스크립트 출처 설명(선택). 예: LXP 3주차 강의 영상 자막",
  "notes_url": "", "quiz_url": "", "graph_url": ""
}

slides-*.json (여러 파일로 나눠 써도 된다. 장 번호 순서로 합친다)
[{"n": 1, "title": "제목", "conclusion": "이 장의 결론 한두 문장", "original": "슬라이드 원문",
  "translation": "번역", "background": "배경 설명", "detail": "상세 설명",
  "example": "예시·문제 풀이(선택)", "lecture": "강의 영상에서 이 장에 대해 설명한 내용(선택)",
  "unverified": "확인하지 못한 부분(선택)", "figures": [그림, ...](선택), "brief": false}, ...]
figures의 그림 하나는 {"from": "slide"|"drawn", "caption": "설명", "file": "fig/s4.png"} 또는
{"from": "drawn", "caption": "설명", "svg": "<svg ...>...</svg>"} 이다. from이 slide면 "슬라이드 원본",
drawn이면 "설명용 도식"으로 표시한다. SVG에는 <script>, <style>, <foreignObject>를 쓰지 않는다. file은 NOTES_DIR 기준 경로다. .svg는 본문에 그대로 넣고,
.png/.jpg/.gif/.webp는 base64로 페이지에 넣는다. 직접 그린 SVG는 템플릿의 클래스(text, .mut, .ln, .lna,
.lnw, .bx, .bxa, .bxw, .bxt, .dot, .dota, .dotw, .dott, .dash)와 화살표 marker(#ar, #ara, #arw)를 쓰면
밝은 테마와 어두운 테마에서 모두 보인다. 슬라이드에서 확인하지 못한 그림 내용을 추정으로 그리지 않는다.
인터랙티브 그림(재생, 한 단계씩, 슬라이더)도 figures에 넣을 수 있다.
- {"from": "drawn"|"example", "caption": "...", "timeline": {...}}: 시간에 따른 스케줄(Gantt).
  timeline = {"T": 칸 수, "rows": [{"id": "T1", "label": "T1 (p=4)", "short": "T1", "base": 1}, ...],
  "cells": {"T1": ["", "R", "W", "C:Q", "B", "K", "D", ...]}, "res": ["Q", "V"],
  "prio": {"T1": [현재 우선순위 또는 null, ...]}, "marks": [{"row": "T1", "t": 0, "type": "rel|dl|done|miss"}],
  "notes": {"3": "구간 3~4의 설명"}, "intro": "시작 설명", "t0": 0, "cw": 28, "lw": 92, "tick": 1,
  "scale": 1, "unit": "ms", "start": 0}  (scale: 눈금 1칸의 실제 값, start: 처음 보여 줄 위치,
  reslabel: "C:이름" 칸의 범례 문구. 예: "{r} 실행". CPU를 행으로 둔 다중 프로세서 그림에 쓴다,
  names: 칸 기호의 이름 바꾸기. 예: {"K": "NPS 때문에 blocked"})
  칸 기호: R 실행, C:자원 자원을 lock한 채 실행, W 대기(선점됨), B blocked, K ceiling 때문에 blocked, D deadlock, "" 없음.
  sched_sim.py가 이 형식을 만든다. 손으로 쓰지 말고 시뮬레이터로 만든다.
- {"from": ..., "caption": "...", "frames": [{"svg": "<svg ...>", "text": "이 단계 설명"}, ...]}: 단계별 그림.
from이 example이면 "슬라이드 예제 재현"으로 표시한다. 인터랙티브 그림과 "wide": true인 그림은 본문 폭 전체를 쓴다.
brief가 true인 장(표지, 목차 등)은 background, detail을 비워도 된다.
sections가 있으면 소목표가 1장부터 마지막 장까지 빈틈과 겹침 없이 이어져야 하고,
brief가 아닌 장은 conclusion을 써야 한다. sections가 없으면 모든 장을 한 화면에 장 번호 순서로 보여 준다.

quiz.json
{"questions": [
  {"type": "mc", "q": "질문", "choices": ["보기", ...], "answer": 0, "explain": "해설", "slides": [5, 6]},
  {"type": "tf", "q": "질문", "answer": true, "explain": "해설", "slides": [7]},
  {"type": "short", "q": "질문", "answer": "모범 답안", "explain": "해설", "slides": [8]},
  {"type": "calc", "q": "질문", "answer": "답", "explain": "풀이", "slides": [9]}
]}
mc의 answer는 0부터 센 보기 번호다.

본문 텍스트 표기(original 제외):
- 빈 줄로 문단을 나눈다.
- "- "로 시작하는 줄은 글머리표, "1. "처럼 시작하는 줄은 번호 목록이다.
- "|"로 시작하는 줄이 이어지면 표가 된다. 첫 줄이 머리글이다.
- "$ "로 시작하는 줄은 수식 한 줄로 보여 준다.
- **굵게**, `코드`, x_{i}(아래 첨자), 2^{1/n}(위 첨자)를 쓸 수 있다.
"""
import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = {"notes": "notes_template.html", "quiz": "quiz_template.html"}
IMG_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp"}
QTYPES = {"mc": "객관식", "tf": "O/X", "short": "서술", "calc": "계산"}


def esc(s):
    return html.escape(str(s), quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"_\{([^{}]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"<sup>\1</sup>", s)
    return s


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    head, body = cells[0], cells[1:]
    out = ['<div class="tw"><table><thead><tr>']
    out += [f"<th>{inline(c)}</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def rich(text):
    """본문 텍스트 표기를 HTML로 바꾼다."""
    if not text:
        return ""
    out = []
    for block in re.split(r"\n\s*\n", str(text).strip()):
        lines = [l for l in block.split("\n") if l.strip()]
        i = 0
        para = []

        def flush():
            if para:
                out.append("<p>" + "<br>".join(inline(p) for p in para) + "</p>")
                para.clear()

        while i < len(lines):
            l = lines[i].strip()
            if l.startswith("|"):
                flush()
                j = i
                while j < len(lines) and lines[j].strip().startswith("|"):
                    j += 1
                out.append(table(lines[i:j]))
                i = j
            elif l.startswith("- ") or re.match(r"\d+\. ", l):
                flush()
                ordered = not l.startswith("- ")
                pat = r"\d+\. " if ordered else r"- "
                items = []
                while i < len(lines) and re.match(pat, lines[i].strip()):
                    items.append(re.sub("^" + pat, "", lines[i].strip()))
                    i += 1
                tag = "ol" if ordered else "ul"
                out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            elif l.startswith("$ "):
                flush()
                out.append(f'<div class="math">{inline(l[2:])}</div>')
                i += 1
            else:
                para.append(l)
                i += 1
        flush()
    return "\n".join(out)


def load(d):
    d = Path(d)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    meta["_dir"] = str(d)
    slides = []
    for f in sorted(d.glob("slides-*.json")):
        slides += json.loads(f.read_text(encoding="utf-8"))
    slides.sort(key=lambda s: s["n"])
    qf = d / "quiz.json"
    quiz = json.loads(qf.read_text(encoding="utf-8")) if qf.exists() else {"questions": []}
    return meta, slides, quiz


def check(meta, slides, quiz):
    errs = []
    for k in ("source", "week", "topic", "title"):
        if not meta.get(k):
            errs.append(f"meta.json: {k}가 비어 있습니다")
    nums = [s["n"] for s in slides]
    dup = sorted({n for n in nums if nums.count(n) > 1})
    if dup:
        errs.append(f"장 번호가 중복됩니다: {dup}")
    if nums:
        miss = sorted(set(range(1, max(nums) + 1)) - set(nums))
        if miss:
            errs.append(f"빠진 장: {miss}")
    secs = meta.get("sections") or []
    if secs:
        nxt = 1
        for sec in secs:
            for k in ("id", "title", "question", "conclusion"):
                if not sec.get(k):
                    errs.append(f"소목표 {sec.get('id', '?')}: {k}가 비어 있습니다")
            if sec.get("from") != nxt or not isinstance(sec.get("to"), int) or sec["to"] < sec["from"]:
                errs.append(f"소목표 {sec.get('id', '?')}: 범위가 {nxt}장부터 이어지지 않습니다")
                break
            nxt = sec["to"] + 1
        else:
            if nums and nxt != max(nums) + 1:
                errs.append(f"소목표가 {nxt - 1}장에서 끝납니다. 마지막 장은 {max(nums)}장입니다")
    for s in slides:
        need = ("title", "original", "translation") if s.get("brief") else ("title", "original", "translation", "background", "detail")
        if secs and not s.get("brief"):
            need += ("conclusion",)
        for k in need:
            if not s.get(k):
                errs.append(f"{s['n']}장: {k}가 비어 있습니다")
        for j, f in enumerate(s.get("figures") or [], 1):
            if f.get("from") not in ("slide", "drawn", "example"):
                errs.append(f"{s['n']}장 그림 {j}: from은 slide, drawn, example 중 하나여야 합니다")
            if not f.get("caption"):
                errs.append(f"{s['n']}장 그림 {j}: caption이 비어 있습니다")
            if f.get("timeline") is not None:
                tl = f["timeline"]
                ids = [r.get("id") for r in tl.get("rows", [])]
                if not isinstance(tl.get("T"), int) or not ids:
                    errs.append(f"{s['n']}장 그림 {j}: timeline의 T 또는 rows가 잘못되었습니다")
                for rid, cells in (tl.get("cells") or {}).items():
                    if rid not in ids or len(cells) != tl.get("T"):
                        errs.append(f"{s['n']}장 그림 {j}: timeline cells[{rid}]의 행 또는 길이가 잘못되었습니다")
                    bad = [c for c in cells if c and c[0] not in "RWBKDC"]
                    if bad:
                        errs.append(f"{s['n']}장 그림 {j}: timeline 칸 기호가 잘못되었습니다 {bad[:3]}")
                continue
            if f.get("frames") is not None:
                for k, fr in enumerate(f["frames"], 1):
                    if not str(fr.get("svg", "")).lstrip().startswith("<svg") or SVG_BAD.search(fr.get("svg", "")):
                        errs.append(f"{s['n']}장 그림 {j}: frames {k}의 svg가 잘못되었습니다")
                    if not fr.get("text"):
                        errs.append(f"{s['n']}장 그림 {j}: frames {k}의 text가 비어 있습니다")
                continue
            svg = f.get("svg")
            if not svg and f.get("file", "").lower().endswith(".svg"):
                fp = Path(meta.get("_dir", ".")) / f["file"]
                svg = fp.read_text(encoding="utf-8") if fp.is_file() else None
            if svg and SVG_BAD.search(svg):
                errs.append(f"{s['n']}장 그림 {j}: SVG에 script, style, foreignObject를 쓸 수 없습니다")
            if f.get("svg"):
                if not str(f["svg"]).lstrip().startswith("<svg"):
                    errs.append(f"{s['n']}장 그림 {j}: svg가 <svg로 시작하지 않습니다")
            elif f.get("file"):
                fp = Path(meta.get("_dir", ".")) / f["file"]
                if not fp.is_file():
                    errs.append(f"{s['n']}장 그림 {j}: 파일이 없습니다 {f['file']}")
                elif fp.suffix.lower() not in IMG_TYPES and fp.suffix.lower() != ".svg":
                    errs.append(f"{s['n']}장 그림 {j}: 지원하지 않는 형식입니다 {fp.suffix}")
            else:
                errs.append(f"{s['n']}장 그림 {j}: svg 또는 file이 필요합니다")
    for i, q in enumerate(quiz.get("questions", []), 1):
        t = q.get("type")
        if t not in QTYPES:
            errs.append(f"퀴즈 {i}번: type이 {t}입니다")
            continue
        for k in ("q", "explain"):
            if not q.get(k):
                errs.append(f"퀴즈 {i}번: {k}가 비어 있습니다")
        if t == "mc":
            ch = q.get("choices") or []
            if len(ch) < 2 or not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(ch):
                errs.append(f"퀴즈 {i}번: 보기 또는 answer가 잘못되었습니다")
        elif t == "tf":
            if not isinstance(q.get("answer"), bool):
                errs.append(f"퀴즈 {i}번: answer는 true 또는 false여야 합니다")
        elif not q.get("answer"):
            errs.append(f"퀴즈 {i}번: answer가 비어 있습니다")
        bad = [n for n in q.get("slides", []) if n not in nums]
        if bad:
            errs.append(f"퀴즈 {i}번: 없는 장을 가리킵니다 {bad}")
    return errs


def links(meta, kind):
    out = []
    if kind == "quiz" and meta.get("notes_url"):
        out.append(f'<a href="{esc(meta["notes_url"])}" target="_blank" rel="noopener">보충본</a>')
    if kind == "notes" and meta.get("quiz_url"):
        out.append(f'<a href="{esc(meta["quiz_url"])}" target="_blank" rel="noopener">퀴즈</a>')
    if meta.get("graph_url"):
        out.append(f'<a href="{esc(meta["graph_url"])}" target="_blank" rel="noopener">지식 그래프</a>')
    return "".join(x.replace("<a ", '<a class="chip" ', 1) for x in out)


def li(items):
    return "\n".join(f"<li>{inline(x)}</li>" for x in items)


SVG_BAD = re.compile(r"<\s*(script|style|foreignObject)\b", re.I)


def figure(f, base):
    """그림 하나를 figure 요소로 만든다."""
    tag = {"slide": "슬라이드 원본", "example": "슬라이드 예제 재현"}.get(f.get("from"), "설명용 도식")
    cap = inline(f.get("caption", ""))
    wide = " wide" if (f.get("wide") or f.get("timeline") is not None or f.get("frames") is not None) else ""
    extag = " ex-tag" if f.get("from") == "example" else ""
    if f.get("timeline") is not None or f.get("frames") is not None:
        tag += " · 재생"
    if f.get("timeline") is not None:
        data = json.dumps(f["timeline"], ensure_ascii=False)
        body = f'<div class="tl" data-tl="{esc(data)}"></div><noscript><p>이 그림은 JavaScript가 필요합니다.</p></noscript>'
        return f'<figure class="fig{wide}{extag}">{body}<figcaption><span class="ftag">{tag}</span>{cap}</figcaption></figure>'
    if f.get("frames") is not None:
        frs = "".join(f'<div class="fr"{"" if k == 0 else " hidden"}>{fr["svg"]}<p class="frt">{inline(fr["text"])}</p></div>'
                      for k, fr in enumerate(f["frames"]))
        return f'<figure class="fig{wide}{extag}"><div class="frm">{frs}</div><figcaption><span class="ftag">{tag}</span>{cap}</figcaption></figure>'
    if f.get("svg"):
        body = f["svg"]
    else:
        fp = Path(base) / f["file"]
        if fp.suffix.lower() == ".svg":
            body = fp.read_text(encoding="utf-8")
        else:
            data = base64.b64encode(fp.read_bytes()).decode("ascii")
            body = f'<img src="data:{IMG_TYPES[fp.suffix.lower()]};base64,{data}" alt="{esc(f.get("caption", ""))}" loading="lazy">'
    cls = ("fig slide-img" if f.get("from") == "slide" else "fig") + wide + extag
    return f'<figure class="{cls}">{body}<figcaption><span class="ftag">{tag}</span>{cap}</figcaption></figure>'


def groups(meta, slides):
    """소목표 목록. sections가 없으면 전체를 한 묶음으로 본다."""
    return meta.get("sections") or [{"id": "all", "title": "장별 내용", "from": slides[0]["n"], "to": slides[-1]["n"]}]


def flow_box(meta):
    """개요 화면의 소목표 목록. 질문과 결론을 한 줄씩 보여 주고 소목표 화면으로 연결한다."""
    secs = meta.get("sections") or []
    if not secs:
        return ""
    items = "".join(
        f'<li><a class="row" href="#sec{esc(x["id"])}"><span class="sq">{esc(x["id"])}</span>'
        f'<span><span class="t">{inline(x["question"])}</span><span class="s">{inline(x["conclusion"])}</span></span>'
        f'<span class="s">{x["from"]}~{x["to"]}장</span></a></li>'
        for x in secs)
    return f'<ul class="rows">{items}</ul>'


def slide_row(s, meta, prev, nxt, names):
    """장 하나. 접으면 결론 한 줄, 펼치면 왼쪽에 슬라이드와 번역, 오른쪽에 설명을 둔다."""
    figs = s.get("figures") or []
    base = meta.get("_dir", ".")
    is_img = lambda f: f.get("from") == "slide" and not any(f.get(k) is not None for k in ("timeline", "frames")) and not f.get("wide")
    imgs = "".join(figure(f, base) for f in figs if is_img(f))
    rest = "".join(figure(f, base) for f in figs if not is_img(f))
    tr = rich(s.get("translation"))
    tabs = ('<div class="tabs"><button type="button" class="chip" data-t="tr" aria-pressed="true">번역</button>'
            '<button type="button" class="chip" data-t="orig" aria-pressed="false">원문</button></div>') if tr else ""
    left = (imgs + tabs + (f'<div class="tr rich">{tr}</div>' if tr else "")
            + f'<div class="orig"><pre>{esc(s["original"])}</pre></div>')
    right = f'<p class="res"><b>이 장의 결론</b> {inline(s["conclusion"])}</p>' if s.get("conclusion") else ""
    for label, k in (("배경", "background"), ("상세 설명", "detail"), ("강의 설명 (영상 스크립트)", "lecture"), ("예시와 풀이", "example")):
        if s.get(k):
            right += f'<div><h3>{label}</h3><div class="rich">{rich(s[k])}</div></div>'
    if s.get("unverified"):
        right += f'<p class="note">확인하지 못한 부분: {inline(s["unverified"])}</p>'
    body = f'<div class="cols"><div class="src">{left}</div><div>{right}</div></div>'
    if rest:
        body += f'<div class="figs"><h3>그림</h3><div class="figgrid">{rest}</div></div>'
    acts = f'<a class="btn step" href="#s{prev}">이전: {prev}장</a>' if prev else ""
    if nxt:
        acts += f'<a class="pri step" href="#s{nxt}">다음: {nxt}장{names.get(nxt, "")}</a>'
    concl = f'<span class="s">{inline(s["conclusion"])}</span>' if s.get("conclusion") else ""
    return (f'<details class="slide" id="s{s["n"]}"><summary><span class="sq">{s["n"]}장</span>'
            f'<span><span class="t">{inline(s["title"])}</span>{concl}</span></summary>'
            f'<div class="body">{body}<div class="acts">{acts}</div></div></details>')


def notes_page(meta, slides):
    secs = groups(meta, slides) if slides else []
    nums = [s["n"] for s in slides]
    # 다음 장이 다른 소목표에 있으면 버튼에 소목표 이름을 함께 적는다.
    names = {x["from"]: f' ({esc(x["id"])}. {inline(x["title"])})' for x in secs[1:]}
    ck = '<span class="ck" hidden>✓<span hidden> 모두 읽음</span></span>'
    label = lambda x: inline(x["title"]) if x["id"] == "all" else f'{esc(x["id"])}. {inline(x["title"])}'
    tabs = '<a class="chip" href="#overview" aria-current="true">개요</a>' + "".join(
        f'<a class="chip" href="#sec{esc(x["id"])}">{ck}{label(x)}</a>' for x in secs)
    views = []
    for k, x in enumerate(secs):
        mine = [s for s in slides if x["from"] <= s["n"] <= x["to"]]
        rows = []
        for s in mine:
            p = nums.index(s["n"])
            rows.append(slide_row(s, meta, nums[p - 1] if p else None, nums[p + 1] if p + 1 < len(nums) else None, names))
        head = f'<p class="s">{label(x)}, {x["from"]}~{x["to"]}장</p>'
        if x.get("question"):
            head += f'<h2 class="big">{inline(x["question"])}</h2><p class="res"><b>결론</b> {inline(x["conclusion"])}</p>'
        acts = f'<a class="btn" href="#sec{esc(secs[k + 1]["id"])}">다음 소목표: {label(secs[k + 1])}</a>' if k + 1 < len(secs) else ""
        if meta.get("quiz_url"):
            acts += f'<a class="pri" href="{esc(meta["quiz_url"])}" target="_blank" rel="noopener">퀴즈 풀기</a>'
        views.append(
            f'<section class="view" id="sec{esc(x["id"])}"><div class="band"><div class="in stack">{head}</div></div>'
            f'<div class="band"><div class="in stack"><div class="top"><div><h2>장별 결론</h2><p class="s count">{len(mine)}장</p></div>'
            f'<button type="button" class="chip all">모두 펼치기</button></div>'
            f'<div class="rows">{"".join(rows)}</div>' + (f'<div class="acts">{acts}</div>' if acts else "") + '</div></div></section>')
    band = lambda title, body: f'<div class="band"><div class="in stack"><h2>{title}</h2>{body}</div></div>'
    formulas = ""
    if meta.get("formulas"):
        rows = "".join(f'<tr><th scope="row">{inline(f["name"])}</th><td class="m">{inline(f["expr"])}</td><td>{inline(f.get("note", ""))}</td></tr>' for f in meta["formulas"])
        formulas = band("핵심 공식", f'<div class="tw formulas"><table><thead><tr><th>이름</th><th>식</th><th>뜻</th></tr></thead><tbody>{rows}</tbody></table></div>')
    prereq = band("먼저 알아야 할 내용", f'<div class="rich"><ul>{li(meta["prereq"])}</ul></div>') if meta.get("prereq") else ""
    extra = f'<p class="note">강의 영상 스크립트: {inline(meta["transcript"])}</p>' if meta.get("transcript") else ""
    if meta.get("unverified"):
        extra += f'<details class="note"><summary>확인하지 못한 부분 {len(meta["unverified"])}건</summary><ul>{li(meta["unverified"])}</ul></details>'
    return {
        "TITLE": esc(meta["title"]),
        "SOURCE": esc(meta["source"]),
        "WEEK": esc(meta["week"]),
        "TOPIC": esc(meta["topic"]),
        "LEAD": inline(meta.get("lead", "")),
        "GOAL": f'<p class="res"><b>주차 목표</b> {inline(meta["goal"])}</p>' if meta.get("goal") else "",
        "FLOW": flow_box(meta),
        "LINKS": links(meta, "notes"),
        "NSLIDES": str(len(slides)),
        "PREREQ": prereq,
        "FORMULAS": formulas,
        "UNVERIFIED": f'<div class="band"><div class="in stack">{extra}</div></div>' if extra else "",
        "TABS": tabs,
        "SLIDES": "\n".join(views),
    }


def evidence(q, meta, slides):
    """문제의 근거가 되는 장의 제목과 결론. 보충본 URL이 있으면 해당 장으로 연결한다."""
    by, base, rows = {s["n"]: s for s in slides}, meta.get("notes_url", ""), ""
    for n in q.get("slides") or []:
        s = by.get(n)
        if not s:
            continue
        concl = f'<span class="s">{inline(s["conclusion"])}</span>' if s.get("conclusion") else ""
        inner = f'<span class="sq">{n}장</span><span><b>{inline(s["title"])}</b>{concl}</span>'
        rows += (f'<a class="ev" href="{esc(base)}#s{n}" target="_blank" rel="noopener">{inner}<i>열기</i></a>' if base
                 else f'<div class="ev">{inner}</div>')
    return f'<div class="why"><h3>이 문제의 근거</h3>{rows}</div>' if rows else ""


def quiz_page(meta, slides, quiz):
    qs = []
    for i, q in enumerate(quiz["questions"], 1):
        t = q["type"]
        if t == "mc":
            long = " long" if max(len(str(c)) for c in q["choices"]) > 14 else ""
            body = f'<div class="choices{long}">' + "".join(
                f'<button type="button" class="ch" data-i="{k}"><span class="k">{k + 1}</span><span>{inline(c)}</span></button>'
                for k, c in enumerate(q["choices"])) + "</div>"
            ans = str(q["answer"])
            shown = f'정답: {q["answer"] + 1}번 {inline(q["choices"][q["answer"]])}'
        elif t == "tf":
            body = '<div class="choices"><button type="button" class="ch" data-i="1"><span class="k">O</span><span>맞다</span></button><button type="button" class="ch" data-i="0"><span class="k">X</span><span>틀리다</span></button></div>'
            ans = "1" if q["answer"] else "0"
            shown = "정답: " + ("O" if q["answer"] else "X")
        else:
            body = (f'<div><label class="s" for="a{i}">내 답</label><textarea id="a{i}" rows="3"></textarea></div>'
                    '<div class="acts"><button type="button" class="btn reveal">정답 보기</button></div>')
            ans = ""
            shown = "정답: " + inline(q["answer"])
        grade = ('<div class="self"><span>내 답이 맞았나요?</span><button type="button" class="chip" data-self="1" aria-pressed="false">맞음</button>'
                 '<button type="button" class="chip" data-self="0" aria-pressed="false">틀림</button></div>') if t in ("short", "calc") else ""
        sol = (f'<div class="sol" hidden><div class="res rich"><p class="ans">{shown}</p>{rich(q["explain"])}</div>'
               f'{grade}{evidence(q, meta, slides)}</div>')
        qs.append(f'<li class="q stack" data-type="{t}" data-ans="{ans}" id="q{i}"><p class="s">{i}번, {QTYPES[t]}</p>'
                  f'<div class="qt" tabindex="-1">{rich(q["q"])}</div>{body}{sol}</li>')
    return {
        "TITLE": esc(meta.get("quiz_title") or meta["title"] + " 퀴즈"),
        "SOURCE": esc(meta["source"]),
        "WEEK": esc(meta["week"]),
        "TOPIC": esc(meta["topic"]),
        "LINKS": links(meta, "quiz"),
        "NQ": str(len(qs)),
        "QUESTIONS": "\n".join(qs),
        "KEY": esc(meta["source"]),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--kind", choices=KINDS)
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    meta, slides, quiz = load(a.dir)
    errs = check(meta, slides, quiz)
    if a.check:
        print("\n".join(errs) if errs else f"문제 없음: {len(slides)}장, 퀴즈 {len(quiz.get('questions', []))}문제")
        sys.exit(1 if errs else 0)
    if not a.kind or not a.out:
        ap.error("--kind와 --out이 필요합니다")
    if errs:
        print("\n".join(errs), file=sys.stderr)
        sys.exit(1)
    vals = notes_page(meta, slides) if a.kind == "notes" else quiz_page(meta, slides, quiz)
    page = (HERE / KINDS[a.kind]).read_text(encoding="utf-8")
    for k, v in vals.items():
        page = page.replace("{{" + k + "}}", v)
    Path(a.out).write_text(page, encoding="utf-8")
    print(f"만듦: {a.out}")


if __name__ == "__main__":
    main()
