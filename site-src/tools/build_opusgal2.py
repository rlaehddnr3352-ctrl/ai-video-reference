"""/prompts/opus-video/ — Claude(Opus 5.5)로 만든 영상 프롬프트 갤러리 (awesome-opus5-5-videos, MIT) 다시 만들기.
사용: python3 build_opusgal2.py <videos.json> <labels.tsv(slug\\t한국어 제목)> <template index.html(10/21 판)> <사이트 폴더> <LICENSE>
- 한국어 제목 703개 전부, 결과물(포스터) 먼저 보기, 원작자 표기, MIT 고지
- 정적 카드 60장(검색엔진용) + 나머지는 data.json을 읽어 60장씩 더 보기
"""
import json, sys, os, re, html, shutil, datetime
vids_p, lab_p, tpl_p, site, lic_p = sys.argv[1:6]
E = html.escape
TODAY = datetime.date.today().isoformat()
BASE = "https://ai-video-reference-kr.netlify.app"
v = json.load(open(vids_p, encoding="utf-8"))
lab = dict(l.rstrip("\n").split("\t", 1) for l in open(lab_p, encoding="utf-8") if "\t" in l)
order = [l.split("\t", 1)[0] for l in open(lab_p, encoding="utf-8") if "\t" in l][:100]  # 앞 100개 = 10/21 추천 순서
hl = {s: i for i, s in enumerate(order)}
CAT = {"motion": "모션그래픽", "explainer": "설명 영상", "3d": "3D 장면", "interactive": "게임·인터랙티브"}
TECH = {"canvas": "Canvas", "svg": "SVG", "threejs": "Three.js", "shader": "셰이더", "gsap": "GSAP", "css": "CSS", "audio": "사운드", "playable": "플레이 가능",
        "particles": "파티클", "pixel": "픽셀아트", "webgl": "WebGL", "physics": "물리", "ai-image": "AI 이미지"}
rows = []
for x in v:
    assert x["slug"] in lab, x["slug"]
    rows.append({"s": x["slug"], "a": x["author"], "u": x["post_url"], "c": x["category"], "t": x.get("tech_tags", []), "p": x["prompt"],
                 "pp": bool(x.get("prompt_partial")), "r": x.get("skillry_url") if x.get("has_remake") else "", "k": lab[x["slug"]],
                 "i": x.get("poster_url", ""), "d": x.get("added", "")})
rows.sort(key=lambda r: (0, hl[r["s"]]) if r["s"] in hl else (1, -int(r["d"].replace("-", "") or 0)))
N = len(rows)
from collections import Counter
cc = Counter(r["c"] for r in rows)

def card(r, i):
    tech = "".join(f'<span class="tg">{E(TECH.get(t, t))}</span>' for t in r["t"])
    part = '<span class="tg warn">프롬프트 일부만 공개</span>' if r["pp"] else ""
    see = r["r"] or r["u"]
    th = (f'<a class="th" href="{E(see)}" target="_blank" rel="noopener nofollow" aria-label="결과 영상 보기: {E(r["k"])}">'
          f'<img src="{E(r["i"])}" alt="" loading="lazy" decoding="async" onerror="this.parentNode.remove()"><span>결과 보기 ↗</span></a>') if r["i"] else ""
    rem = f'<a class="lnk" href="{E(r["r"])}" target="_blank" rel="noopener nofollow">다시 만든 영상 ↗</a>' if r["r"] else ""
    return f'''<li class="pc" data-c="{r["c"]}" id="p-{E(r["s"])}">{th}
  <div class="hd"><span class="no">{i+1:03d}</span><span class="cat">{CAT.get(r["c"], r["c"])}</span>{tech}{part}</div>
  <h3>{E(r["k"])}</h3>
  <p class="by">원작자 <a href="https://x.com/{E(r["a"])}" target="_blank" rel="noopener nofollow">@{E(r["a"])}</a></p>
  <pre class="pp">{E(r["p"])}</pre>
  <div class="act"><button class="cp" type="button">프롬프트 복사</button><button class="more" type="button">펼치기</button><button class="emb" type="button" data-u="{E(r["u"])}">여기서 원본 보기</button><a class="lnk" href="{E(r["u"])}" target="_blank" rel="noopener nofollow">원본 게시물 ↗</a>{rem}</div>
  <div class="ev"></div>
</li>'''

PAGE = 60
tpl = open(tpl_p, encoding="utf-8").read()
head = tpl[:tpl.index("<main")]
tail = tpl[tpl.index("</main>"):]
title = f"Claude로 만든 영상 프롬프트 {N}개 — 모션그래픽·설명 영상·3D·게임"
desc = f"Claude Opus 5.5에게 코드로 영상을 만들게 해서 화제가 된 영상 {N}편의 실제 프롬프트 모음. 결과물을 먼저 보고 고르고, 한국어 제목으로 찾고, 프롬프트를 복사해 내 제품으로 바꿔 쓰세요."
head = re.sub(r"<title>.*?</title>", f"<title>{E(title)} | AI 영상 레퍼런스 보관함</title>", head, count=1)
for prop in ('name="description"', 'property="og:description"'):
    head = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + E(desc), head, count=1)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title) + " | AI 영상 레퍼런스 보관함", head, count=1)
# 구조화 데이터 다시
lds = [json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "description": desc, "url": BASE + "/prompts/opus-video/",
                   "dateModified": TODAY, "isPartOf": {"@type": "WebSite", "name": "AI 영상 레퍼런스 보관함", "url": BASE + "/"}}, ensure_ascii=False),
       json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Claude로 만든 영상 프롬프트", "numberOfItems": N,
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": r["k"], "url": f"{BASE}/prompts/opus-video/#p-{r['s']}"} for i, r in enumerate(rows[:100])]}, ensure_ascii=False)]
ld_blocks = re.findall(r'<script type="application/ld\+json">.*?</script>', head, flags=re.S)
for old, new in zip(ld_blocks, lds):
    head = head.replace(old, f'<script type="application/ld+json">{new}</script>', 1)
# 메뉴: '영상 프롬프트'는 우리 예시 50편 페이지로
head = head.replace('<a href="../../prompts/opus-video/">영상 프롬프트</a>', '<a href="../../prompts/video/">영상 프롬프트</a>')
CSS = """<style>
.pc .th{position:relative;display:block;margin:-14px -14px 6px;border-radius:14px 14px 0 0;overflow:hidden;background:var(--bg);aspect-ratio:16/9}
.pc .th img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}
.pc .th:hover img{transform:scale(1.03)}
.pc .th span{position:absolute;right:8px;bottom:8px;font-size:12px;background:rgba(0,0,0,.72);color:#fff;border-radius:6px;padding:2px 8px}
.note{font-size:14px;line-height:1.7;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:0 0 18px}
</style>"""
head = head.replace("</head>", CSS + "\n</head>", 1) if "</head>" in head else head + CSS
chips = f'<button type="button" data-c="" aria-pressed="true">전체 {N}</button>' + "".join(
    f'<button type="button" data-c="{c}" aria-pressed="false">{CAT[c]} {cc[c]}</button>' for c in ("motion", "explainer", "3d", "interactive"))
main = f'''<main class="wide">
  <span class="eyebrow">PROMPTS · 업데이트 {TODAY}</span>
  <h1>Claude로 만든 영상 프롬프트 {N}개</h1>
  <p class="lede">Claude Opus 5.5에게 영상을 <b>코드(HTML·Canvas·SVG·Three.js)로</b> 만들게 해서 화제가 된 영상들의 실제 프롬프트예요. <b>결과물을 먼저 보고</b> 마음에 드는 걸 고른 뒤, 프롬프트를 복사해서 내 제품 이름만 바꿔 따라 해 보세요. 실사 영상 AI 없이 글자·숫자가 깨지지 않는 모션그래픽, 설명 영상, 3D 장면, 미니 게임까지 만들 수 있어요.</p>
  <ol class="howto">
    <li><b>1. 결과부터 보기</b>카드 위 그림을 누르면 결과 영상(다시 만든 영상 또는 원본 게시물)이 열려요.</li>
    <li><b>2. 프롬프트 복사</b>Claude Code에 붙여넣고 주제·문구·색, [your product] 같은 부분을 내 것으로 바꿔요.</li>
    <li><b>3. 영상으로 뽑기</b>"1/30초마다 프레임을 찍어 MP4로 합쳐 줘"라고 하면 돼요. 자세한 방법은 <a href="../../guide/code-motion-video.html#faq">코드 모션 가이드</a>에 있어요.</li>
  </ol>
  <p class="note">한 줄짜리 프롬프트("15초짜리 모션그래픽으로 네 실력을 보여 줘")도 많아요. 한 줄로 여러 버전을 받아 하나를 고르고, 그다음부터 장면 단위로 고치는 게 가장 빨라요. 남의 영상을 그대로 다시 만들어 올리지 말고 형식·기법만 참고해 내 내용으로 바꾸세요. 우리가 직접 만든 예시는 <a href="../video/">영상 프롬프트 50편</a>, 기법별로는 <a href="../code-motion/">코드 모션 기법 166편</a>에 있어요.</p>
  <div class="flt">
    <input id="q" type="search" placeholder="검색: 출시 영상, 로고, 3D, 게임, 설명, 9:16, Remotion …" aria-label="프롬프트 검색">
    <div class="chips" id="cats">{chips}</div>
    <div class="chips"><span class="cnt" id="cnt">{N}개 중 {PAGE}개 표시 중</span></div>
  </div>
  <ol class="grid" id="grid">{"".join(card(r, i) for i, r in enumerate(rows[:PAGE]))}</ol>
  <button class="moreall" id="loadAll" type="button">{PAGE}개 더 보기</button>
  <div class="cta"><b>내 제품으로 바로 만들어 보기</b><span>카메라 무빙·조명·스타일·모션그래픽 기법 카드를 고르면 영상 AI용 프롬프트가 자동으로 완성돼요.</span><a class="btn" href="../../#dict">레퍼런스 사전 열기</a></div>
  <p class="credit">이 목록의 데이터는 깃허브 <a href="https://github.com/yihui-dev/awesome-opus5-5-videos" target="_blank" rel="noopener">yihui-dev/awesome-opus5-5-videos</a>(MIT 라이선스, Copyright (c) 2026 yihui-dev)를 바탕으로 한국어 제목과 분류를 붙여 정리했어요. 카드 위 그림과 '다시 만든 영상'은 <a href="https://skillry.dev/ai-videos/opus-5-5" target="_blank" rel="noopener">Skillry 갤러리</a>에서 불러와요. 각 프롬프트와 영상의 권리는 원작자에게 있고, 카드마다 원본 게시물을 연결했어요. <a href="LICENSE.txt">라이선스 전문</a></p>
'''
JS = """<script>
(function(){
  var CAT=%s, TECH=%s, PAGE=%d, rows=null, cat="", q="", shown=PAGE;
  var grid=document.getElementById("grid"), cnt=document.getElementById("cnt"), more=document.getElementById("loadAll");
  function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
  function card(r,i){var see=r.r||r.u;
    return '<li class="pc" data-c="'+r.c+'" id="p-'+esc(r.s)+'">'+(r.i?'<a class="th" href="'+esc(see)+'" target="_blank" rel="noopener nofollow" aria-label="결과 영상 보기: '+esc(r.k)+'"><img src="'+esc(r.i)+'" alt="" loading="lazy" decoding="async" onerror="this.parentNode.remove()"><span>결과 보기 ↗</span></a>':'')+'<div class="hd"><span class="no">'+String(i+1).padStart(3,"0")+'</span><span class="cat">'+(CAT[r.c]||r.c)+'</span>'+r.t.map(function(x){return '<span class="tg">'+esc(TECH[x]||x)+'</span>';}).join("")+(r.pp?'<span class="tg warn">프롬프트 일부만 공개</span>':'')+'</div><h3>'+esc(r.k)+'</h3><p class="by">원작자 <a href="https://x.com/'+esc(r.a)+'" target="_blank" rel="noopener nofollow">@'+esc(r.a)+'</a></p><pre class="pp">'+esc(r.p)+'</pre><div class="act"><button class="cp" type="button">프롬프트 복사</button><button class="more" type="button">펼치기</button><button class="emb" type="button" data-u="'+esc(r.u)+'">여기서 원본 보기</button><a class="lnk" href="'+esc(r.u)+'" target="_blank" rel="noopener nofollow">원본 게시물 ↗</a>'+(r.r?'<a class="lnk" href="'+esc(r.r)+'" target="_blank" rel="noopener nofollow">다시 만든 영상 ↗</a>':'')+'</div><div class="ev"></div></li>';}
  function list(){var ql=q.toLowerCase(), out=[]; rows.forEach(function(r,i){ if(cat && r.c!==cat) return; if(ql && (r.k+" "+r.p+" "+r.a+" "+r.t.join(" ")+" "+(CAT[r.c]||"")).toLowerCase().indexOf(ql)<0) return; out.push([r,i]); }); return out;}
  function render(){ if(!rows) return; var L=list(); grid.innerHTML=L.slice(0,shown).map(function(x){return card(x[0],x[1]);}).join("");
    cnt.textContent=L.length+"개 중 "+Math.min(shown,L.length)+"개 표시 중"; more.hidden=shown>=L.length; more.textContent=Math.min(PAGE,L.length-shown)+"개 더 보기"; }
  function load(cb){ if(rows) return cb(); fetch("data.json").then(function(r){return r.json();}).then(function(d){rows=d; cb();}); }
  document.getElementById("cats").addEventListener("click",function(e){var b=e.target.closest("button"); if(!b) return; cat=b.dataset.c; shown=PAGE; this.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",String(x===b));}); load(render);});
  more.addEventListener("click",function(){ shown+=PAGE; load(render); });
  var tmr; document.getElementById("q").addEventListener("input",function(){var v=this.value; clearTimeout(tmr); tmr=setTimeout(function(){q=v.trim(); shown=PAGE; load(render);},200);});
  var wjs=false;
  grid.addEventListener("click",function(e){ var li=e.target.closest(".pc"); if(!li) return;
    if(e.target.classList.contains("cp")){ var t=li.querySelector(".pp").textContent; (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){e.target.textContent="복사했어요";setTimeout(function(){e.target.textContent="프롬프트 복사";},1500);},function(){var s=document.createRange();s.selectNodeContents(li.querySelector(".pp"));var sel=getSelection();sel.removeAllRanges();sel.addRange(s);}); }
    if(e.target.classList.contains("more")){ li.classList.toggle("open"); e.target.textContent=li.classList.contains("open")?"접기":"펼치기"; }
    if(e.target.classList.contains("emb")){ var ev=li.querySelector(".ev"); if(ev.innerHTML){ev.innerHTML="";e.target.textContent="여기서 원본 보기";return;}
      ev.innerHTML='<blockquote class="twitter-tweet" data-dnt="true" data-conversation="none"><a href="'+e.target.dataset.u.replace("x.com","twitter.com")+'">원본 게시물</a></blockquote>'; e.target.textContent="원본 닫기";
      if(!wjs){wjs=true; var s=document.createElement("script"); s.src="https://platform.twitter.com/widgets.js"; s.async=true; document.body.appendChild(s);} else if(window.twttr&&twttr.widgets) twttr.widgets.load(ev); }
  });
  if(location.hash && location.hash.indexOf("#p-")===0 && !document.getElementById(location.hash.slice(1))){ shown=100000; load(function(){render(); var el=document.getElementById(location.hash.slice(1)); if(el) el.scrollIntoView();}); }
})();
</script>""" % (json.dumps(CAT, ensure_ascii=False), json.dumps(TECH, ensure_ascii=False), PAGE)
# tail: 기존 스크립트 블록을 새 것으로 교체(GoatCounter 등 나머지는 유지)
old_js = re.search(r"<script>\n\(function\(\)\{.*?\}\)\(\);\n</script>", tail, flags=re.S)
assert old_js
tail = tail.replace(old_js.group(0), JS, 1)
D = os.path.join(site, "prompts/opus-video"); os.makedirs(D, exist_ok=True)
open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(head + main + tail)
json.dump(rows, open(os.path.join(D, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
shutil.copy(lic_p, os.path.join(D, "LICENSE.txt"))
print("rows", N, dict(cc), "page", len(head + main + tail))
