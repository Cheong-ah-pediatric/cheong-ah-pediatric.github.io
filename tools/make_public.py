"""미리보기용 index.html을 공개용 묶음으로 바꿉니다.
사용: python3 make_public.py <미리보기 index.html> <출력 폴더> <공개 주소, 예: https://cheongah.kr>
- 빈칸('확인 후 입력')과 미리보기 전용 문구를 숨깁니다.
- canonical, og:url, og:image, JSON-LD url을 공개 주소로 채웁니다.
- robots.txt, sitemap.xml을 만듭니다.
"""
import json, re, sys, shutil, os, datetime

src, outdir, base = sys.argv[1], sys.argv[2], sys.argv[3].rstrip("/")
here = os.path.dirname(os.path.abspath(src))
s = open(src, encoding="utf-8").read()

# 1) 미리보기 전용 메타 제거
s, n = re.subn(r'<meta name="claude:search"[^>]*>\n', "", s); assert n == 1

# 2) canonical / og
head = (f'<link rel="canonical" href="{base}/">\n'
        f'<meta property="og:url" content="{base}/">\n'
        f'<meta property="og:site_name" content="청아소아청소년과">\n'
        f'<meta property="og:image" content="{base}/og-image.jpg">\n'
        f'<link rel="icon" href="favicon.png">')
s, n = re.subn(r'<!-- 공개 주소가 정해지면[^>]*-->', head, s); assert n == 1

# 3) JSON-LD에 공개 주소
m = re.search(r'(<script type="application/ld\+json">\n)(.*?)(\n</script>)', s, re.S)
data = json.loads(m.group(2))
blocks = data if isinstance(data, list) else data.get("@graph", [data])
def fix(o):
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k == "@id" and isinstance(v, str) and v.startswith("#"):
                o[k] = f"{base}/{v}"
            else:
                fix(v)
    elif isinstance(o, list):
        for x in o: fix(x)
fix(data)
for b in blocks:
    t = b.get("@type")
    t = t if isinstance(t, list) else [t]
    if "MedicalClinic" in t:
        b["url"] = f"{base}/"
        b["logo"] = f"{base}/logo.png"
        b["image"] = f"{base}/og-image.jpg"
s = s[:m.start(2)] + json.dumps(data, ensure_ascii=False, indent=1) + s[m.end(2):]

# 4) 빈칸 숨기기
s, n1 = re.subn(r'<p class="tbdline">.*?</p>', "", s)
n2 = 1
s, n3 = re.subn(r'공개 주소에 올리면 이 자리에 지도가 보입니다\.', '지도가 보이지 않으면 아래 지도 앱 링크를 눌러 주세요.', s)
assert (n1, n2, n3) == (2, 1, 1), (n1, n2, n3)
for bad in ["확인 후 입력", 'class="tbd"', "초안", "미리보기", "claude:"]:
    assert bad not in s, bad

os.makedirs(outdir, exist_ok=True)
open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(s)
for f in ["logo.png", "allergy-report-sample.jpg", "doc-choi.jpg", "doc-cheon.jpg", "doc-lee.jpg", "og-image.jpg", "favicon.png"]:
    shutil.copy(os.path.join(here, f), outdir)
feed = os.path.join(outdir, "feed.json")
if not os.path.exists(feed):
    shutil.copy(os.path.join(here, "feed.json"), feed)

# 5) robots.txt — 검색·AI 검색 수집기 모두 허용
open(os.path.join(outdir, "robots.txt"), "w").write(f"""# 청아소아청소년과 — 모든 검색엔진과 AI 검색 수집기를 허용합니다.
User-agent: *
Allow: /

# 명시적으로 허용 (Google, 네이버, Bing, ChatGPT 검색, Perplexity, Claude, Daum)
User-agent: Googlebot
User-agent: Yeti
User-agent: Bingbot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: GPTBot
User-agent: PerplexityBot
User-agent: ClaudeBot
User-agent: Claude-SearchBot
User-agent: Daum
Allow: /

Sitemap: {base}/sitemap.xml
""")
today = datetime.date.today().isoformat()
open(os.path.join(outdir, "sitemap.xml"), "w").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{base}/</loc><lastmod>{today}</lastmod></url>
</urlset>
""")
print("ok", outdir, base)
