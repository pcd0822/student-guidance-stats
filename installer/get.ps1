# 생활지도·학생선도 통계 — 최신판 내려받기 (installer\install.bat 이 부른다)
# GitHub 에서 최신 릴리스 원본을 받아 풀고 scripts\install.ps1 로 넘긴다.
#
# 주의: 이 내용을 install.bat 안의 한 줄 명령(powershell -Command "...")으로 두면
# 보안 프로그램이 「내려받아 실행하는 명령 줄」로 보고 실행 자체를 막는다("Access is denied", v1.0.6 까지).
# 그래서 반드시 이 파일로 두고 install.bat 은 -File 로만 부른다(tests/test_installer.py 가 지킨다).
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$repo = $env:GS_REPO
if (-not $repo) { $repo = 'pcd0822/student-guidance-stats' }
$dest = $env:GS_DEST
if (-not $dest) { $dest = Join-Path $env:USERPROFILE 'GuidanceStats' }
$src = $env:GS_SOURCE

if (-not $src) {
  try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $work = Join-Path $env:TEMP ('gs_' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $work | Out-Null
    # 최신 릴리스 이름을 알아낸다. 요청 한도 등으로 못 알아내면 main 을 받는다
    $ref = 'heads/main'
    try {
      $rel = Invoke-RestMethod -UseBasicParsing -Uri ('https://api.github.com/repos/' + $repo + '/releases/latest')
      if ($rel.tag_name) { $ref = 'tags/' + $rel.tag_name }
    } catch { }
    Write-Host ('  최신판을 내려받습니다: ' + $repo + ' (' + $ref + ')')
    $zip = Join-Path $work 'src.zip'
    Invoke-WebRequest -UseBasicParsing -Uri ('https://github.com/' + $repo + '/archive/refs/' + $ref + '.zip') -OutFile $zip
    Expand-Archive -Path $zip -DestinationPath $work -Force
    $src = (Get-ChildItem -Path $work -Directory | Select-Object -First 1).FullName
  } catch {
    Write-Host ''
    Write-Host '최신판을 내려받지 못했습니다.' -ForegroundColor Red
    Write-Host ('  원인: ' + $_.Exception.Message)
    Write-Host '  인터넷 연결을 확인하고 다시 실행하십시오. 학교 인터넷에서 github.com 이 막혀 있으면 README 의 「직접 설치」를 따르십시오.'
    Write-Host '  계속 안 되면 이 창의 내용을 사진으로 보내 주십시오.'
    exit 1
  }
}

$installer = Join-Path $src 'scripts\install.ps1'
if (-not (Test-Path $installer)) {
  Write-Host ('설치 스크립트를 찾지 못했습니다: ' + $installer) -ForegroundColor Red
  exit 1
}
& powershell -NoProfile -ExecutionPolicy Bypass -File $installer -Source $src -Dest $dest
exit $LASTEXITCODE
