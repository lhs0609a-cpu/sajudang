<#
  성신당 개발 명령 모음 (Windows).  사용:  .\dev.ps1 <명령>

  == 파이썬 ==
    setup          Python 3.11 venv 생성 + 의존성 설치
    test           pytest 전량
    engine-check   ★ 2주차 관문 — 테스트 + 분포 + 중복률
    dist           분포 검증 (3,000명)
    dup            훅 중복률
    hook-concern   ★ 훅이 고른 고민을 보는가 — 글자로 잽니다 (--show)
    ladder         ★ 값 사다리 — 값이 오르면 실제로 더 주는가
    reach          릴레이 규칙 도달률 재기 (--write 로 규칙 파일에 기록)
    crosscheck     ★ sxtwl 없는 독립 계산과 절입·여덟 글자 대조
    fixtures       회귀 케이스 50건 생성
    sheet          대조표(대조표.md) 뽑기
    plan           ★ 회귀 50건 — 무엇부터 볼지
    fill <파일>     받아적은 기대값을 대조 (--write 로 fixtures 에 써넣음)
    funnel         ★ 퍼널 — 어디서 나가는가 (FUNNEL_KEY 필요)
    admin-pass     주인 자리 아이디·비밀번호 걸기 (해시만 저장)
    prompts        ★ 명령어 감사 — 그 화면에 맞게 적혀 있는가 (--why)
    prompt-use     화면별 쓰임 다시 박기 (--write)
    migrate-sqlite 로컬 SQLite 로 마이그레이션 왕복 시험
    screens        화면 연결 그래프 — 고아·막다른·죽은 버튼
    subject        ★ 주어 감사 — 누구 얘긴지 안 적힌 문장 찾기
    worth          ★ 값값 점수 — 치른 값이 아깝지 않은가 (100점)
    skim           ★ 훑어읽기 — 강조만 읽어도 말이 되는가 (--show)
    same           ★ 같은 글 — 어느 자리가 스무 사람·여섯 고민에 겹치나
    text           ★ 글 감사 — 조사·보이지 않는 글자·낮추는 말
    hours          ★ 때 칸 감사 — 네 시간 칸이 시주를 얼마나 틀리나
    buttons        ★ 버튼 말투 — 손님이 누르는 것은 손님의 말인가
    voice          ★ 말투 감사 — 한 사람 안에서 말투가 갈리는가 (--show)
    say            ★ 말풍선 길이 — 한 번에 쏟는 자리 (--show)
    face <id> <파일>  ★ 초상 한 장 넣기 — ✦ 지우고 규격 맞추고 바탕 빼고
    figures        ★ 신살 인물 발주서 13명 (--write)
    drama          ★ 연출 점수 — 다음 화가 보고 싶어지는가 (--why)
    dull           ★ 한 장 안의 끼어듦 — 같은 괄호·이치·시키는 일 (--show 1)
    point          ★ 같은 **뜻**을 몇 곳에서 말하나 · 설득이 서는가 (--n 100)
    verdict        ★ 줄마다 무슨 일을 하나 — 단정·그림·인과·이음 (--n 100)
    loop           ★ 루프 이음새 — 배경이 다시 돌 때 튀는가 (--fix --all)
    flow           전체 플로우 훑기 — 32화면을 실제 브라우저로 열어 확인
    api            API 서버 (http://localhost:8000/docs)
    infra          postgres + redis 컨테이너
    migrate        알렘빅 upgrade head
    seed           마스터 시드 적재
    notify         알림 예약 (--dry 로 미리보기)
    renew          ★ 달삯 갱신 — 기본은 보기만. 긁으려면 --charge

  == 프론트 ==
    web-pull       G: 소스 → 로컬 작업본으로 복사 + npm install
    web            로컬 작업본에서 next dev (http://localhost:3000)
    web-build      로컬 작업본에서 타입체크 + 프로덕션 빌드
    web-push       로컬 작업본 → G: 로 되돌려 넣기

  ★ 왜 프론트만 따로 도는가
    이 저장소는 구글 드라이브에 있습니다. 드라이브 마운트는 파일 쓰기가
    로컬 대비 약 170배 느리고, NTFS 가 아니라 정션(mklink /J)도 안 됩니다.
    node_modules 3만 개를 여기 풀면 동기화가 끝나지 않습니다.

    그래서 **소스만** 로컬로 미러링해 개발하고(web-pull → web),
    끝나면 되돌려 넣습니다(web-push). node_modules 는 로컬에만 남습니다.
#>
param([Parameter(Position = 0)][string]$Task = "help",
      [Parameter(ValueFromRemainingArguments = $true)][string[]]$Rest)

$Root    = $PSScriptRoot
$VenvDir = "$env:USERPROFILE\.venvs\sajudang"
$Py      = "$VenvDir\Scripts\python.exe"
$WebWork = "$env:LOCALAPPDATA\sajudang-web"

# web-pull 이 로컬로 옮기는 것 — 소스만. node_modules/.next 는 로컬에만 산다.
$WebSources = @(
  @{ From = "apps\web";              To = "apps\web" },
  @{ From = "packages\shared-types"; To = "packages\shared-types" }
)
$WebExclude = @("node_modules", ".next", "out")

function Need-Venv {
  if (-not (Test-Path $Py)) {
    Write-Host "venv 가 없습니다. 먼저:  .\dev.ps1 setup" -ForegroundColor Yellow
    exit 1
  }
}

function Mirror($src, $dst) {
  if (-not (Test-Path $dst)) { New-Item -ItemType Directory -Force $dst | Out-Null }
  $args = @($src, $dst, "/MIR", "/NFL", "/NDL", "/NJH", "/NJS", "/NP")
  foreach ($x in $WebExclude) { $args += @("/XD", $x) }
  robocopy @args | Out-Null
  # robocopy 는 0~7 이 정상
  if ($LASTEXITCODE -ge 8) { Write-Host "복사 실패: $src" -ForegroundColor Red; exit 1 }
}

function Web-Pull {
  foreach ($m in $WebSources) {
    Mirror "$Root\$($m.From)" "$WebWork\$($m.To)"
  }
  Write-Host "소스를 로컬로 옮겼습니다: $WebWork" -ForegroundColor Green
  Push-Location "$WebWork\apps\web"
  npm install --no-audit --no-fund
  Pop-Location
}

function Need-Web {
  if (-not (Test-Path "$WebWork\apps\web\node_modules")) {
    Write-Host "먼저:  .\dev.ps1 web-pull" -ForegroundColor Yellow
    exit 1
  }
}

switch ($Task) {

  # ── 파이썬 ────────────────────────────────────────────────
  "setup" {
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
      Write-Host "uv 가 필요합니다:  pip install uv" -ForegroundColor Yellow; exit 1
    }
    uv python install 3.11
    uv venv $VenvDir --python 3.11
    # ★ 검사와 도구까지 도는 벌로 깝니다 (requirements-dev.txt).
    #   Pillow 가 빠져 있어 새 기계에서 관문이 두 건 넘어졌습니다.
    #   배포 이미지는 여전히 requirements.txt 만 봅니다 (Dockerfile).
    uv pip install --python $Py -r "$Root\requirements-dev.txt"
    & $Py -c "import sxtwl, zoneinfo; zoneinfo.ZoneInfo('Asia/Seoul'); print('OK: sxtwl + tzdata')"
  }

  "test"    { Need-Venv; Push-Location $Root; & $Py -m pytest tests -q; Pop-Location }
  "dist"    { Need-Venv; Push-Location $Root; & $Py tools\distribution.py; Pop-Location }
  "dup"     { Need-Venv; Push-Location $Root; & $Py tools\dup_rate.py; Pop-Location }
  "hook-concern" { Need-Venv; Push-Location $Root; & $Py tools\hook_concern.py @Rest; Pop-Location }
  "ladder"  { Need-Venv; Push-Location $Root; & $Py tools\price_ladder.py; Pop-Location }
  "reach"   { Need-Venv; Push-Location $Root; & $Py tools\relay_reach.py @Rest; Pop-Location }
  "crosscheck" { Need-Venv; Push-Location $Root; & $Py tools\crosscheck.py @Rest; Pop-Location }
  "screens" { Need-Venv; Push-Location $Root; & $Py tools\screen_graph.py; Pop-Location }
  "subject" { Need-Venv; Push-Location $Root; & $Py tools\subject_audit.py @Rest; Pop-Location }
  "worth"   { Need-Venv; Push-Location $Root; & $Py tools\worth_score.py @Rest; Pop-Location }
  "skim"    { Need-Venv; Push-Location $Root; & $Py tools\skim_audit.py @Rest; Pop-Location }
  "same"    { Need-Venv; Push-Location $Root; & $Py tools\same_audit.py @Rest; Pop-Location }
  "text"    { Need-Venv; Push-Location $Root; & $Py tools\text_audit.py @Rest; Pop-Location }
  "hours"   { Need-Venv; Push-Location $Root; & $Py tools\hour_bucket_audit.py; Pop-Location }
  "buttons" { Need-Venv; Push-Location $Root; & $Py tools\button_voice_audit.py @Rest; Pop-Location }
  "voice"   { Need-Venv; Push-Location $Root; & $Py tools\voice_audit.py @Rest; Pop-Location }
  "say"     { Need-Venv; Push-Location $Root; & $Py tools\say_length.py @Rest; Pop-Location }
  "face"    { Need-Venv; Push-Location $Root; & $Py tools\place_char.py @Rest; Pop-Location }
  "busts"   { Need-Venv; Push-Location $Root; & $Py tools\bust_align.py @Rest; Pop-Location }
  "figures" { Need-Venv; Push-Location $Root; & $Py tools\figure_sheet.py @Rest; Pop-Location }
  "drama"   { Need-Venv; Push-Location $Root; & $Py tools\drama_audit.py @Rest; Pop-Location }
  # 내 얘기 같은가 — 그림(비유) · 장면(사례) · 내 수를 천 자당으로 셉니다
  "likeme"  { Need-Venv; Push-Location $Root; & $Py tools\like_me.py @Rest; Pop-Location }
  # 쉬움 × 날카로움 — 한 표로. 둘 다 낮은 자리부터 보시오
  "sharp"   { Need-Venv; Push-Location $Root; & $Py tools\sharp_easy.py @Rest; Pop-Location }
  # 쉬운 말 — 스무 사람 · 모든 화면 전부
  "easy"    { Need-Venv; Push-Location $Root; & $Py tools\easy_all.py @Rest; Pop-Location }
  # 한 장 **안**의 끼어듦 — 같은 괄호·같은 이치·시키는 일·파는 말 (docs/21 §6.9)
  #   easy 와 다른 것을 잽니다: 앞은 문장 하나가 흐린가, 이건 한 장이 겹치는가
  "dull"    { Need-Venv; Push-Location $Root; & $Py tools\dull_audit.py @Rest; Pop-Location }
  # 같은 **뜻**을 몇 곳에서 말하나. 글자가 아니라 뜻이오 (docs/45 §9 ⑤)
  #   ★ **곳**을 보시오 — 한 컷이 두 문장으로 말하는 것은 겹침이 아니오
  "point"   { Need-Venv; Push-Location $Root; & $Py tools\same_point.py @Rest; Pop-Location }
  # 줄마다 **무슨 일을 하는가** — 단정·그림·끊음·인과·이음 (docs/45 §6)
  #   ★ 「그밖」 칸이 크면 자를 의심하시오. 백분율은 그다음이오
  "verdict" { Need-Venv; Push-Location $Root; & $Py tools\verdict_mix.py @Rest; Pop-Location }
  # 배경이 다시 돌 때 튀는가 (--fix --all 로 고침). ffmpeg 이 필요합니다.
  "loop"    { Need-Venv; Push-Location $Root; & $Py tools\loop_seam.py @Rest; Pop-Location }
  # 그림을 맡기기 **전에** — 명령어가 그 화면에 맞는가
  "prompts" { Need-Venv; Push-Location $Root; & $Py tools\prompt_audit.py @Rest; Pop-Location }
  # 화면을 옮겼으면 쓰임을 다시 박는다
  "prompt-use" { Need-Venv; Push-Location $Root; & $Py tools\prompt_use.py @Rest; Pop-Location }
  "flow" {
    Need-Venv
    $target = if ($Rest) { $Rest[0] } else { "http://localhost:3000" }
    Push-Location $Root; & $Py tools\flow_check.py $target; Pop-Location
  }
  "fixtures"{ Need-Venv; Push-Location $Root; & $Py tools\make_fixtures.py @Rest; Pop-Location }
  "sheet"   { Need-Venv; Push-Location $Root; & $Py tools\fixture_sheet.py 대조표.md; Pop-Location }

  # 새 글·고친 글을 네이버·빙에 바로 알린다 (docs/15 §8). 기본은 찍기만 — 보내려면 --send
  #   ★ 배포한 **뒤에**. 구글은 IndexNow 를 안 받습니다 (지도 + 서치 콘솔)
  "indexnow" { Need-Venv; Push-Location $Root; & $Py tools\indexnow.py @Rest; $code = $LASTEXITCODE; Pop-Location; exit $code }

  "shipos" {
    # SHIP OS 관제탑 — 준비도 · 끊긴 배선 · 릴리스 게이트 · 다음 할 일
    Need-Venv; Push-Location $Root
    $env:PYTHONPATH = "services/api"
    & $Py tools\shipos_report.py $Rest
    $code = $LASTEXITCODE; Pop-Location; exit $code
  }

  "shipos-scan" {
    # 코드에서 사실을 긁어 seed 에 찍습니다. 소스를 고쳤으면 다시 돌리세요.
    Need-Venv; Push-Location $Root
    & $Py tools\shipos_scan.py $Rest
    $code = $LASTEXITCODE; Pop-Location; exit $code
  }

  "engine-check" {
    Need-Venv; Push-Location $Root
    # ★ 찍어 둔 사실이 소스와 같은가 — **제일 먼저** 봅니다.
    #   어긋난 채로 아래 검사를 돌리면 관제탑만 옛말을 하는 것이
    #   아니라, 그 옛말을 근거로 「다 됐다」고 배포합니다.
    & $Py tools\shipos_scan.py --check; if ($LASTEXITCODE) { Pop-Location; exit 1 }
    & $Py -m pytest tests -q;          if ($LASTEXITCODE) { Pop-Location; exit 1 }
    & $Py tools\crosscheck.py 300;     if ($LASTEXITCODE) { Pop-Location; exit 1 }
    & $Py tools\distribution.py;       if ($LASTEXITCODE) { Pop-Location; exit 1 }
    & $Py tools\dup_rate.py;           if ($LASTEXITCODE) { Pop-Location; exit 1 }
    # ★ 훅이 **고른 고민을 보는가**. 갈래가 아니라 글자를 셉니다 —
    #   한 줄만 갈려도 「갈린 마디」로 세면 58%가 같은 채로 통과합니다.
    & $Py tools\hook_concern.py;      if ($LASTEXITCODE) { Pop-Location; exit 1 }
    & $Py tools\subject_audit.py;      if ($LASTEXITCODE) { Pop-Location; exit 1 }
    & $Py tools\text_audit.py;         if ($LASTEXITCODE) { Pop-Location; exit 1 }
    # ★ 훑어읽기 — 강조만 읽어도 말이 되는가. 값이 오르면 훑어읽기도
    #   늘어야 합니다 (19,900원 21줄 · 0원 9.8줄).
    & $Py tools\skim_audit.py;         if ($LASTEXITCODE) { Pop-Location; exit 1 }
    Pop-Location
    Write-Host "engine-check 통과" -ForegroundColor Green
    Write-Host "※ 회귀 50건은 독립 계산(crosscheck)으로 채워 잠갔습니다." -ForegroundColor Yellow
    Write-Host "  유파가 갈리는 20건(zi·jieqi)은 만세력 앱 대조가 남아 있습니다: .\dev.ps1 plan" -ForegroundColor Yellow
  }

  "api" {
    Need-Venv; Push-Location "$Root\services\api"
    # 열쇠가 없으면 영업 정보 문이 503 으로 닫힙니다(keyguard). 그건
    # 배포에서 맞는 규칙인데, 개발에서는 **연출 점수까지 같이 막힙니다** —
    # 화면을 고치면서 점수를 봐야 하는 자리라 여기서만 임시 열쇠를 답니다.
    # 배포는 진짜 열쇠를 환경변수로 받으므로 이 줄이 닿지 않습니다.
    if (-not $env:FUNNEL_KEY) {
      $env:FUNNEL_KEY = "dev"
      Write-Host "FUNNEL_KEY 가 없어 'dev' 로 띄웁니다 (개발 전용)" -ForegroundColor DarkGray
    }
    # 주인 문(아이디·비밀번호)은 .env 에 있습니다. 평문은 없고 해시뿐입니다.
    # 저장소에 안 실립니다(.gitignore). 바꾸려면 .\dev.ps1 admin-pass
    $envFile = Join-Path $Root ".env"
    if (Test-Path $envFile) {
      Get-Content $envFile | ForEach-Object {
        if ($_ -match '^\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*)$') {
          $n = $Matches[1]; $v = $Matches[2].Trim()
          if (-not [Environment]::GetEnvironmentVariable($n)) {
            [Environment]::SetEnvironmentVariable($n, $v)
          }
        }
      }
      if ($env:ADMIN_EMAIL) {
        Write-Host "주인 문: $env:ADMIN_EMAIL" -ForegroundColor DarkGray
      }
    }
    & $Py -m uvicorn main:app --reload --port 8000
    Pop-Location
  }

  # 주인 비밀번호를 새로 건다. 평문은 어디에도 안 적힙니다 — 해시만.
  "admin-pass" {
    Need-Venv; Push-Location $Root
    & $Py tools\admin_pass.py @Rest
    Pop-Location
  }

  "infra"   { docker compose up -d postgres redis }

  "migrate" {
    Need-Venv
    if (-not $env:DATABASE_URL) {
      Write-Host "DATABASE_URL 을 먼저 설정하세요." -ForegroundColor Yellow; exit 1
    }
    Push-Location $Root; & $Py -m alembic upgrade head; Pop-Location
  }

  "seed" {
    Need-Venv; Push-Location "$Root\services\api"; & $Py -m scripts.seed; Pop-Location
  }

  "renew" {
    # ★ 돈이 오가는 도구요. 기본은 **보기만** 하고, --charge 를 붙여야 긁소.
    Need-Venv; Push-Location "$Root\services\api"; & $Py -m scripts.renew @Rest; Pop-Location
  }

  "notify" {
    Need-Venv; Push-Location "$Root\services\api"; & $Py -m scripts.notify @Rest; Pop-Location
  }

  # ── 프론트 ────────────────────────────────────────────────
  "plan" { Need-Venv; & $Py "$Root\tools\fill_expected.py" --plan }
  "fill" {
    Need-Venv
    if (-not $Rest) { Write-Host "받아적은 파일을 주세요:  .\dev.ps1 fill 받아적음.txt" -ForegroundColor Yellow; exit 1 }
    & $Py "$Root\tools\fill_expected.py" @Rest
  }
  "funnel" { Need-Venv; & $Py "$Root\tools\funnel.py" @Rest }
  "migrate-sqlite" {
    Need-Venv
    # ★ 마이그레이션을 실제로 돌려 본다. 안 하면 영영 미검증으로 남는다.
    $tmp = Join-Path $env:TEMP ("sajudang-mig-" + [guid]::NewGuid().ToString("N").Substring(0,8))
    New-Item -ItemType Directory -Force $tmp | Out-Null
    # 역슬래시를 슬래시로. 정규식이라 '\\' 두 자로 적어야 합니다.
    $env:DATABASE_URL = "sqlite:///" + ($tmp -replace '\\', '/') + "/m.sqlite"
    Write-Host "DATABASE_URL = $env:DATABASE_URL" -ForegroundColor Cyan
    $ok = $true
    foreach ($step in @("upgrade head", "downgrade base", "upgrade head")) {
      Write-Host "  alembic $step" -ForegroundColor DarkGray
      & $Py -m alembic $step.Split(" ")
      if ($LASTEXITCODE -ne 0) { $ok = $false; break }
    }
    Remove-Item -Recurse -Force $tmp -EA SilentlyContinue
    Remove-Item Env:DATABASE_URL -EA SilentlyContinue
    if ($ok) { Write-Host "마이그레이션 왕복 OK" -ForegroundColor Green }
    else { Write-Host "마이그레이션 실패" -ForegroundColor Red; exit 1 }
  }
  "web-pull" { Web-Pull }

  "web" {
    Need-Web
    Push-Location "$WebWork\apps\web"
    Write-Host "작업본: $WebWork\apps\web  (편집도 여기서 하고, 끝나면 web-push)" -ForegroundColor Cyan
    npm run dev
    Pop-Location
  }

  "web-build" {
    Need-Web
    Push-Location "$WebWork\apps\web"
    npx tsc --noEmit; if ($LASTEXITCODE) { Pop-Location; exit 1 }
    npm run build
    Pop-Location
  }

  "web-push" {
    if (-not (Test-Path "$WebWork\apps\web")) {
      Write-Host "로컬 작업본이 없습니다." -ForegroundColor Yellow; exit 1
    }
    foreach ($m in $WebSources) {
      Mirror "$WebWork\$($m.To)" "$Root\$($m.From)"
    }
    Write-Host "로컬 작업본을 G: 로 되돌렸습니다." -ForegroundColor Green
  }

  default { Get-Help $PSCommandPath -Detailed }
}
