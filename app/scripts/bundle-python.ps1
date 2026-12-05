# Windows twin of bundle-python.sh (#355, #223): builds app\resources\ for the machine it runs on, x64 or ARM64 Windows (no cross-building).
#   python\   python-build-standalone 3.12 (python.exe at its root) with door's locked packages, by hash, wheels only
#   door\   src\ (the prompts in src\door\prompts\ with it) and profile.example\, as in a checkout
#   bin\      chromium\ (the Chromium headless shell that prints CVs, #165; Chrome for Testing has no Windows ARM build: win64, emulated, on ARM too)
# Pinned in scripts\bundle.lock.json; downloads cached in app\.bundle-cache\ (DOOR_BUNDLE_CACHE).
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$App = Resolve-Path (Join-Path $PSScriptRoot '..')
$Repo = Resolve-Path (Join-Path $App '..')
$Out = Join-Path $App 'resources'
$Cache = if ($env:DOOR_BUNDLE_CACHE) { $env:DOOR_BUNDLE_CACHE } else { Join-Path $App '.bundle-cache' }
$Lock = Get-Content (Join-Path $App 'scripts\bundle.lock.json') -Raw | ConvertFrom-Json
# The workflow names the installer's architecture (DOOR_BUNDLE_ARCH: arm64 or x64); by hand it is the machine's.
$Want = if ($env:DOOR_BUNDLE_ARCH) { $env:DOOR_BUNDLE_ARCH } elseif ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { 'arm64' } else { 'x64' }
if ($Want -notin 'arm64', 'x64') { throw "bundle-python.ps1: DOOR_BUNDLE_ARCH is arm64 or x64, not $Want" }
$Arm = $Want -eq 'arm64'
$Triple = if ($Arm) { 'aarch64-pc-windows-msvc' } else { 'x86_64-pc-windows-msvc' }
if (-not $Arm -and $env:PROCESSOR_ARCHITECTURE -ne 'AMD64') { throw "bundle-python.ps1: only x64 and ARM64 Windows are packaged" }

function Fetch([string]$Url, [string]$Want) {
  New-Item -ItemType Directory -Force -Path $Cache | Out-Null
  $File = Join-Path $Cache ([uri]::UnescapeDataString(($Url -split '/')[-1]))
  if (-not (Test-Path $File) -or (Get-FileHash $File -Algorithm SHA256).Hash.ToLower() -ne $Want) {
    Write-Host "downloading $(Split-Path $File -Leaf)"
    Invoke-WebRequest -Uri $Url -OutFile "$File.part"
    Move-Item -Force "$File.part" $File
  }
  $Got = (Get-FileHash $File -Algorithm SHA256).Hash.ToLower()
  if ($Got -ne $Want) { throw "checksum mismatch for ${File}: $Got, wanted $Want" }
  return $File
}

if (Test-Path $Out) { Remove-Item -Recurse -Force $Out }
New-Item -ItemType Directory -Force -Path (Join-Path $Out 'bin'), (Join-Path $Out 'door') | Out-Null

# 1. the Python runtime
$Py = $Lock.python
$PyUrl = $Py.url.Replace('{tag}', $Py.tag).Replace('{version}', $Py.version).Replace('{triple}', $Triple)
tar -xzf (Fetch $PyUrl $Py.sha256.$Triple) -C $Out
$Python = Join-Path $Out 'python\python.exe'
# the installer is only what it says: its python.exe must be the architecture asked for
$Machine = (& $Python -c 'import platform; print(platform.machine())').Trim()
if ($Machine -ne $(if ($Arm) { 'ARM64' } else { 'AMD64' })) { throw "the bundled python.exe is $Machine, not the $Want build asked for" }

# 2. door's packages, from poetry.lock's main group, by hash, wheels only
$Req = Join-Path $Cache 'requirements.txt'
$Lines = & $Python (Join-Path $App 'scripts\lock_requirements.py') (Join-Path $Repo 'poetry.lock')
$Lines | Set-Content -Encoding utf8 $Req
$env:PIP_CACHE_DIR = Join-Path $Cache 'pip'
& $Python -s -m pip install --quiet --disable-pip-version-check --no-deps --require-hashes --only-binary=:all: --no-compile -r $Req
if ($LASTEXITCODE -ne 0) { throw 'pip install failed' }

# 3. door itself, laid out as in a checkout
robocopy (Join-Path $Repo 'src') (Join-Path $Out 'door\src') /E /XD __pycache__ /NFL /NDL /NJH /NJS | Out-Null
robocopy (Join-Path $Repo 'profile.example') (Join-Path $Out 'door\profile.example') /E /NFL /NDL /NJH /NJS | Out-Null

# 4. the Chromium headless shell, pinned in src\door\core\downloads\chromium_pin.json (the pin `doctor --fix` installs from too)
$Cr = Get-Content (Join-Path $Repo 'src\door\core\downloads\chromium_pin.json') -Raw | ConvertFrom-Json
$CrUrl = $Cr.url.Replace('{version}', $Cr.version).Replace('{key}', 'win64')
Expand-Archive -Force -Path (Fetch $CrUrl $Cr.platforms.'win64'.sha256) -DestinationPath (Join-Path $Out 'bin\chromium')

# 5. trim, drop pip, compile once (the app runs with PYTHONDONTWRITEBYTECODE)
$Lib = Join-Path $Out 'python\Lib'
foreach ($Dir in 'test', 'idlelib', 'tkinter', 'turtledemo', 'ensurepip', 'site-packages\pip') { Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $Lib $Dir) }
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue (Join-Path $Out 'python\tcl')
Get-ChildItem (Join-Path $Lib 'site-packages') -Directory -Filter 'pip-*.dist-info' | Remove-Item -Recurse -Force
Get-ChildItem (Join-Path $Lib 'site-packages') -Recurse -Directory -Include 'tests', 'test' -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
& $Python -s -m compileall -q -j 0 $Lib (Join-Path $Out 'door\src') | Out-Null
Write-Host "bundled for $Triple into $Out"
