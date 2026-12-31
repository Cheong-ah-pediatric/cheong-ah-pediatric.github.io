"""feed.json 갱신: 네이버 블로그 RSS 최신 3개 + (토큰이 있으면) 인스타그램 최신 3개.
공개 후 GitHub Actions에서 하루 몇 번 실행합니다.
네이버는 다른 사이트에서 사진을 바로 불러오는 것을 막으므로, 대표 사진은 site/feed/에 저장해 씁니다."""
import glob, hashlib, html, json, os, re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

BLOG_RSS = "https://rss.blog.naver.com/cheongah77.xml"
OUT = sys.argv[1] if len(sys.argv) > 1 else "site/feed.json"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (homepage feed updater)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

IMGDIR = os.path.join(os.path.dirname(OUT) or ".", "feed")
def save_image(url, key=None):
    """대표 사진을 site/feed/에 저장하고 페이지에서 쓸 경로를 돌려줍니다. 실패하면 빈칸(아이콘 표시)."""
    name = key or hashlib.sha256(url.encode()).hexdigest()[:16]
    have = glob.glob(os.path.join(IMGDIR, name + ".*"))
    if have: return "feed/" + os.path.basename(have[0])
    try:
        data = get(url)
        ext = ("jpg" if data[:3] == b"\xff\xd8\xff" else "png" if data[:4] == b"\x89PNG" else
               "gif" if data[:4] == b"GIF8" else "webp" if data[8:12] == b"WEBP" else "")
        if not ext or len(data) > 2_000_000: return ""
        os.makedirs(IMGDIR, exist_ok=True)
        with open(os.path.join(IMGDIR, f"{name}.{ext}"), "wb") as f: f.write(data)
        return f"feed/{name}.{ext}"
    except Exception as e:
        print("사진 실패:", e); return ""

def blog():
    root = ET.fromstring(get(BLOG_RSS))
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip().split("?")[0]
        date = it.findtext("pubDate") or ""
        try: date = parsedate_to_datetime(date).strftime("%Y-%m-%d")
        except Exception: date = ""
        desc = it.findtext("description") or ""
        m = re.search(r'<img[^>]+src="(https://[^"]+)"', desc)
        if link.startswith("https://"):
            items.append({"title": title, "url": link, "date": date, "image": save_image(html.unescape(m.group(1))) if m else ""})
        if len(items) == 3: break
    return items

IG = "https://graph.instagram.com"
def insta():
    token = os.environ.get("IG_TOKEN")
    if not token: return []
    data = json.loads(get(f"{IG}/me/media?fields=id,permalink,caption,media_type,media_url,thumbnail_url,timestamp"
                          f"&limit=12&access_token={token}"))
    posts = sorted(data.get("data", []), key=lambda p: p.get("timestamp") or "", reverse=True)[:3]
    out = []
    for p in posts:
        cap = [t.strip() for t in (p.get("caption") or "").splitlines() if t.strip()]
        t = p.get("timestamp") or ""   # 인스타 시각은 UTC라 한국 날짜로 바꿉니다
        try: day = (datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=9)).strftime("%Y-%m-%d")
        except ValueError: day = ""
        pic = p.get("thumbnail_url") or (p.get("media_url") if p.get("media_type") != "VIDEO" else "")
        out.append({"title": cap[0][:60] if cap else "인스타그램 글", "url": p.get("permalink", ""), "date": day,
                    "image": save_image(pic, "ig" + str(p.get("id", ""))) if pic else ""})   # 사진 주소가 매번 바뀌어 글 번호로 저장
    return out

def renew():
    """키는 60일짜리라 실행할 때마다 연장합니다. 키 자체는 절대 출력하지 않습니다."""
    token = os.environ.get("IG_TOKEN")
    if not token: return
    try:
        r = json.loads(get(f"{IG}/refresh_access_token?grant_type=ig_refresh_token&access_token={token}"))
        print("인스타 키 연장:", int(r.get("expires_in", 0)) // 86400, "일 남음,",
              "키 그대로" if r.get("access_token") == token else "새 키로 바뀜(저장된 키 교체 필요)")
    except Exception as e:
        print("인스타 키 연장 안 됨(발급 후 24시간 전이면 정상):", e)

old = {}
if os.path.exists(OUT):
    try: old = json.load(open(OUT, encoding="utf-8"))
    except Exception: old = {}
feed = {"blog": old.get("blog", []), "insta": old.get("insta", [])}
try: feed["blog"] = blog() or feed["blog"]
except Exception as e: print("blog 실패:", e)
try: feed["insta"] = insta() or feed["insta"]
except Exception as e:
    print("insta 실패:", e)
    if os.environ.get("GITHUB_OUTPUT"): open(os.environ["GITHUB_OUTPUT"], "a").write("insta_failed=1\n")
renew()
if feed["blog"] == old.get("blog") and feed["insta"] == old.get("insta"):
    feed["updated"] = old.get("updated")   # 바뀐 글이 없으면 파일을 그대로 둡니다(불필요한 커밋 방지)
else:
    feed["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
json.dump(feed, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
used = {p.get("image") for p in feed["blog"] + feed["insta"]}
for f in glob.glob(os.path.join(IMGDIR, "*")):   # 더 이상 쓰지 않는 사진 정리
    if "feed/" + os.path.basename(f) not in used: os.remove(f)
print("blog", len(feed["blog"]), "insta", len(feed["insta"]))
