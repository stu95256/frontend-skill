$ErrorActionPreference = 'Stop'

$transferDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $transferDir

$sevenZip = Get-Command 7z -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -First 1
if (-not $sevenZip -and (Test-Path 'C:\Program Files\7-Zip\7z.exe')) {
    $sevenZip = 'C:\Program Files\7-Zip\7z.exe'
}
if (-not $sevenZip) {
    throw '7z.exe not found. Install 7-Zip or add 7z to PATH.'
}

$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ("frontend-skill-transfer-" + [Guid]::NewGuid().ToString('N'))
$stageRoot = Join-Path $tempRoot 'frontend-skill'
New-Item -ItemType Directory -Path $stageRoot -Force | Out-Null

try {
    foreach ($dir in @('skills', 'agents', 'instructions')) {
        Copy-Item -Path (Join-Path $repoRoot $dir) -Destination (Join-Path $stageRoot $dir) -Recurse -Force
    }

    $extSource = Join-Path $repoRoot 'extensions\frontend-review-dispatcher'
    $extTarget = Join-Path $stageRoot 'extensions\frontend-review-dispatcher'
    New-Item -ItemType Directory -Path $extTarget -Force | Out-Null
    foreach ($entry in @('package.json', 'package-lock.json', 'tsconfig.json', '.vscodeignore', 'README.md', 'LICENSE', 'src', 'scripts', 'frontend-review-dispatcher.vsix')) {
        $itemPath = Join-Path $extSource $entry
        if (Test-Path $itemPath) {
            Copy-Item -Path $itemPath -Destination (Join-Path $extTarget $entry) -Recurse -Force
        }
    }

    New-Item -ItemType Directory -Path (Join-Path $stageRoot 'scripts') -Force | Out-Null
    foreach ($script in @('install-vscode-chat.sh', 'validate_skill_catalog.py')) {
        Copy-Item -Path (Join-Path $repoRoot "scripts\$script") -Destination (Join-Path $stageRoot "scripts\$script") -Force
    }

    New-Item -ItemType Directory -Path (Join-Path $stageRoot 'tests') -Force | Out-Null
    foreach ($testFile in @('test_vscode_conversion.py', 'test_review_evidence.py', 'test_review_preflight.py')) {
        $testPath = Join-Path $repoRoot "tests\$testFile"
        if (Test-Path $testPath) {
            Copy-Item -Path $testPath -Destination (Join-Path $stageRoot "tests\$testFile") -Force
        }
    }

    New-Item -ItemType Directory -Path (Join-Path $stageRoot 'docs') -Force | Out-Null
    foreach ($doc in @('SKILL_REPLACEMENT_RESEARCH.zh-TW.md', 'AGENT_USAGE_GUIDE.zh-TW.md', 'VS_CODE_BYOK_COMPATIBILITY_AUDIT.zh-TW.md', 'VM_COPY_GUIDE.zh-TW.md', 'VS_CODE_CHAT_SETUP.zh-TW.md')) {
        $docPath = Join-Path $repoRoot "docs\$doc"
        if (Test-Path $docPath) {
            Copy-Item -Path $docPath -Destination (Join-Path $stageRoot "docs\$doc") -Force
        }
    }

    foreach ($rootFile in @('README.md', 'SKILL_SOURCES.md', 'requirements-dev.txt')) {
        Copy-Item -Path (Join-Path $repoRoot $rootFile) -Destination (Join-Path $stageRoot $rootFile) -Force
    }

    Get-ChildItem -Path $stageRoot -Directory -Filter '__pycache__' -Recurse -Force | Remove-Item -Recurse -Force
    Get-ChildItem -Path $stageRoot -File -Include '*.pyc', '*.pyo' -Recurse -Force | Remove-Item -Force

    $archivePath = Join-Path $transferDir 'frontend-skill.7z'
    if (Test-Path $archivePath) {
        Remove-Item -Path $archivePath -Force
    }

    Push-Location $tempRoot
    try {
        & $sevenZip a -t7z $archivePath 'frontend-skill' | Out-Null
        if ($LASTEXITCODE -ne 0) {
            throw "7z failed with exit code $LASTEXITCODE"
        }
    }
    finally {
        Pop-Location
    }

    $transferTxt = Join-Path $transferDir 'transfer.txt'
    $sha256Txt = Join-Path $transferDir 'frontend-skill.7z.sha256.txt'
    [Convert]::ToBase64String([IO.File]::ReadAllBytes($archivePath), [Base64FormattingOptions]::InsertLineBreaks) | Set-Content -Encoding ascii $transferTxt
    (Get-FileHash $archivePath -Algorithm SHA256).Hash.ToLowerInvariant() | Set-Content -Encoding ascii $sha256Txt

    Write-Host "Built: $archivePath"
    Write-Host "Built: $transferTxt"
    Write-Host "Built: $sha256Txt"
}
finally {
    if (Test-Path $tempRoot) {
        Remove-Item -Path $tempRoot -Recurse -Force
    }
}
