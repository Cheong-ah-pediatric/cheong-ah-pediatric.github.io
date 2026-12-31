#!/bin/sh
# 사용: sh tools/set_domain.sh https://새주소   (예: https://cheongah.kr)
# site/ 안의 모든 주소(canonical, og, 구조화 데이터, sitemap, robots)를 한 번에 바꿉니다.
set -e
NEW="${1%/}"
OLD=$(sed -n 's/.*rel="canonical" href="\([^"]*\)\/".*/\1/p' site/index.html)
[ -n "$NEW" ] && [ -n "$OLD" ] || { echo "주소를 넣어 주세요"; exit 1; }
for f in site/index.html site/robots.txt site/sitemap.xml; do
  python3 -c "import sys;p=sys.argv[1];s=open(p,encoding='utf-8').read().replace(sys.argv[2],sys.argv[3]);open(p,'w',encoding='utf-8').write(s)" "$f" "$OLD" "$NEW"
done
echo "바꿈: $OLD -> $NEW"
