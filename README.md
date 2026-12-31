# 청아소아청소년과 홈페이지

공개 주소: **https://cheong-ah-pediatric.github.io/** (GitHub 무료 주소, 도메인 없음)

지금은 샘플 기간이라 `site/index.html`에 검색 막기(noindex) 줄이 들어 있습니다. 내용이 확정되면 그 줄을 지우고 다시 올린 뒤 검색 등록을 합니다.

- `site/` : 공개되는 파일 (index.html, 이미지, feed.json, robots.txt, sitemap.xml, .nojekyll)
- `tools/update_feed.py` : 인스타·블로그 최신 글 3개를 feed.json에 넣는 스크립트
- `.github/workflows/deploy.yml` : main에 올리면 공개, 매일 한국시간 9시·15시·21시에 최신 글 갱신 후 다시 공개

## GitHub 설정 (한 번만)
1. **Cheong-ah-pediatric 계정**으로 로그인해 **Public** 저장소를 이름 **`cheong-ah-pediatric.github.io`** 로 만듭니다.
   (개인 계정 winter0918-oss에서 만들면 이 주소가 되지 않습니다.)
   (이 이름이어야 주소 맨 앞에 홈페이지가 열리고 robots.txt·sitemap.xml도 주소 맨 앞에 놓입니다.)
2. 이 폴더 내용을 그대로 올립니다. 숨김 폴더 `.github`와 숨김 파일 `site/.nojekyll`이 빠지지 않게 합니다.
3. 저장소 Settings → Pages → Build and deployment → Source: **GitHub Actions**.
4. Actions 탭에서 첫 실행이 초록색이 되면 https://cheong-ah-pediatric.github.io/ 에서 보입니다.
5. (선택) 인스타 자동 갱신: Settings → Secrets and variables → Actions에 `IG_TOKEN`(인스타 비즈니스 계정 토큰). 없으면 인스타 카드는 프로필로 연결됩니다.

뼈나이 퀴즈(https://cheong-ah-pediatric.github.io/bone-age-quiz/)와 알레르기 보고서는 같은 계정의 별도 저장소라 주소가 그대로입니다.
이 저장소에 `bone-age-quiz`라는 폴더를 만들지 않는 한 겹치지 않습니다.

## 공개 후 검색 등록 순서
구글 서치 콘솔 → 네이버 서치어드바이저 → Bing 웹마스터(구글에서 가져오기). 각 사이트에 sitemap.xml 주소를 제출합니다.

## 나중에 도메인을 사면 (선택)
1. `sh tools/set_domain.sh https://새도메인` 으로 모든 주소를 바꿉니다.
2. 가비아 DNS: A 레코드 @ → 185.199.108.153 / 185.199.109.153 / 185.199.110.153 / 185.199.111.153, CNAME www → `cheong-ah-pediatric.github.io.` (끝 마침표 필수)
3. Settings → Pages → Custom domain에 도메인 입력 → Save → (최대 24시간 뒤) Enforce HTTPS.
   이 저장소에 도메인을 걸면 같은 계정의 다른 페이지(뼈나이 퀴즈 등)도 새 도메인 아래 주소로 옮겨지고, 옛 주소는 GitHub가 넘겨 줍니다.
