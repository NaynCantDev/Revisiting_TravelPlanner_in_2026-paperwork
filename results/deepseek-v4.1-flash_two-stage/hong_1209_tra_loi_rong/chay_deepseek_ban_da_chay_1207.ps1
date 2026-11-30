<#
Chạy lại pipeline GỐC TravelPlanner (two-stage) với DeepSeek V4.1 Flash qua OpenRouter. Viết ngày 30/11/2026.
File MỚI; chay_lai_goc.ps1 và proxy_doi_model.py giữ nguyên, không sửa.

Giống lượt Gemini (chay_lai_goc.ps1):
  - Sinh plan: scripts\chay_song_song.py, gọi đúng ReactAgent và Planner của code gốc (commit 98f73a4); có chạy tiếp.
  - Parse: scripts\parse_song_song.py (prompt và hàm gọi parser của code gốc), parser gh/gpt-4o qua 9router trên máy.
  - Chấm: combination.py và eval.py gốc khi đủ tập; cham_tam.py khi chưa đủ.
Khác lượt Gemini:
  - Model: deepseek/deepseek-v4.1-flash-1017 qua OpenRouter, key CHU_DEEPSEEK_API_KEY trong D:\claudecodetravel\.env.
  - Proxy: scripts\proxy_openrouter.py. Đặt mức suy nghĩ (-SuyNghi, mặc định medium), ghim nhà cung cấp (-NhaCungCap,
    mặc định fireworks: cùng giá DeepSeek chính hãng; key này bị OpenRouter loại DeepSeek chính hãng), cộng dồn tiền,
    tự dừng khi chạm -NganSachUSD (mặc định 4.5 USD, tính theo tổng tiền key đã tiêu), khi OpenRouter trả 401/402/403,
    hoặc khi gặp lỗi cấu hình (400, 404 No endpoints found).
  - Kết quả để riêng ở D:\TravelPlanner_retry\ket_qua_deepseek\ (không lẫn với ket_qua\ của Gemini).
  - Tên model trong file kết quả: deepseek-v4.1-flash-via-gpt-4-branch (có chữ gpt-4 để code gốc vào nhánh GPT-4:
    temperature 0, max_tokens 256, stop '\n', giống lượt Gemini).

Các bước (-Buoc):
  kiem_tra : kiểm key (còn bao nhiêu tiền), model, nhà cung cấp; nạp code gốc + dữ liệu + 1 agent. KHÔNG gọi model.
  sinh     : (mặc định) sinh plan, -SoLuong luồng (mặc định 10). Tắt giữa chừng thì chạy lại đúng lệnh để làm nốt.
  parse    : parse các câu đã sinh (cần 9router trên máy đang bật). Đủ tập thì tự chạy combination.py + eval.py gốc.
  cham_tam : chấm tạm các câu đã parse bằng eval_score gốc.
  dung     : tắt các proxy còn sót của script này.

Cách chạy:
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_deepseek.ps1 -Buoc kiem_tra
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_deepseek.ps1
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_deepseek.ps1 -Buoc parse
#>
param(
    [ValidateSet('kiem_tra', 'sinh', 'parse', 'cham_tam', 'dung')] [string]$Buoc = 'sinh',
    [ValidateSet('validation', 'test')] [string]$Tap = 'validation',
    [int]$SoLuong = 10,
    [ValidateSet('medium', 'low', 'high', 'off', 'default')] [string]$SuyNghi = 'medium',
    [string]$NhaCungCap = 'fireworks',     # 30/11: key này không dùng được DeepSeek chính hãng (OpenRouter trả 404 No endpoints found)
    [double]$NganSachUSD = 4.5,
    [int]$SoLuongParse = 3,
    [string]$ParserModel = 'gh/gpt-4o'
)
$ErrorActionPreference = 'Stop'
$Root      = 'D:\TravelPlanner_retry'
$Repo      = Join-Path $Root 'TravelPlanner'
$Py        = Join-Path $Root '.venv\Scripts\python.exe'
$Scripts   = Join-Path $Root 'scripts'
$EnvFile   = 'D:\claudecodetravel\.env'
$KeyEnv    = 'CHU_DEEPSEEK_API_KEY'
$ModelOR   = 'deepseek/deepseek-v4.1-flash-1017'
$ModelName = 'deepseek-v4.1-flash-via-gpt-4-branch'
$Out       = Join-Path $Root 'ket_qua_deepseek'
$GenDir    = Join-Path $Out 'two-stage'
$TmpDir    = Join-Path $Out 'tmp'
$SubDir    = Join-Path $Out 'submission'
if ($Tap -eq 'validation') { $PortSinh = 18082; $PortParse = 18092 } else { $PortSinh = 18083; $PortParse = 18093 }
$LogSinh   = Join-Path $Out ("proxy_sinh_" + $Tap + ".jsonl")
$Flag      = Join-Path $Out ("DUNG_" + $Tap + ".txt")
New-Item -ItemType Directory -Force -Path $Out, $GenDir, $TmpDir, $SubDir | Out-Null

function Stop-ProxyCong([int]$Cong) {
    Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*proxy_*.py*' -and $_.CommandLine -like ("*--port " + $Cong + " *") } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

function Wait-Cong([int]$Cong, [int]$Giay = 30) {
    for ($i = 0; $i -lt $Giay * 2; $i++) {
        if (Get-NetTCPConnection -LocalPort $Cong -State Listen -ErrorAction SilentlyContinue) { return $true }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Invoke-KiemTra {
    Write-Host "=== KIỂM TRA ($Tap): key, model, nhà cung cấp, code gốc. KHÔNG gọi model ==="
    & $Py -X utf8 -c @"
import requests
from dotenv import dotenv_values
k = (dotenv_values(r'$EnvFile').get('$KeyEnv') or '').strip()
print('Key $KeyEnv trong .env:', 'có' if k else 'KHÔNG CÓ')
d = requests.get('https://openrouter.ai/api/v1/key', headers={'Authorization': 'Bearer ' + k}, timeout=30).json().get('data', {})
print('OpenRouter: đã tiêu', d.get('usage'), 'USD | hạn mức', d.get('limit'), 'USD | còn', d.get('limit_remaining'), 'USD')
e = requests.get('https://openrouter.ai/api/v1/models/$ModelOR/endpoints', timeout=60).json().get('data', {}).get('endpoints', [])
print('Model $ModelOR có', len(e), 'nhà cung cấp; có DeepSeek chính hãng:', any(x.get('provider_name') == 'DeepSeek' for x in e))
"@
    if ($LASTEXITCODE -ne 0) { throw 'Kiểm key/model lỗi' }
    $env:OPENAI_API_BASE = "http://127.0.0.1:$PortSinh/v1"
    $env:OPENAI_API_KEY  = 'proxy-thay-bang-key-that'
    & $Py -X utf8 (Join-Path $Scripts 'chay_song_song.py') --set_type $Tap --model_name $ModelName --output_dir $GenDir --kiem_tra
    if ($LASTEXITCODE -ne 0) { throw 'chay_song_song.py --kiem_tra lỗi' }
}

function Invoke-Sinh {
    Stop-ProxyCong $PortSinh
    $pArgs = @('-X', 'utf8', (Join-Path $Scripts 'proxy_openrouter.py'), '--port', "$PortSinh", '--env-file', $EnvFile, '--key-env', $KeyEnv,
               '--model', $ModelOR, '--log', $LogSinh, '--flag', $Flag, '--budget-usd', "$NganSachUSD", '--reasoning', $SuyNghi,
               '--provider', $NhaCungCap)
    $px = Start-Process -FilePath $Py -ArgumentList $pArgs -NoNewWindow -PassThru `
          -RedirectStandardOutput (Join-Path $Out ("proxy_sinh_" + $Tap + "_stdout.txt")) -RedirectStandardError (Join-Path $Out ("proxy_sinh_" + $Tap + "_stderr.txt"))
    if (-not (Wait-Cong $PortSinh)) { throw "Proxy không lên ở cổng $PortSinh; xem $Out\proxy_sinh_${Tap}_stderr.txt" }
    Start-Sleep -Seconds 2
    Get-Content (Join-Path $Out ("proxy_sinh_" + $Tap + "_stdout.txt")) -Encoding UTF8 | Write-Host
    if (Test-Path $Flag) { Stop-ProxyCong $PortSinh; throw ("Không chạy: " + (Get-Content $Flag -Raw -Encoding UTF8)) }
    $env:OPENAI_API_BASE = "http://127.0.0.1:$PortSinh/v1"
    $env:OPENAI_API_KEY  = 'proxy-thay-bang-key-that'
    Write-Host "=== SINH ($Tap, $SoLuong luồng, DeepSeek V4.1 Flash, suy nghĩ $SuyNghi, nhà cung cấp $NhaCungCap, hạn mức $NganSachUSD USD) ==="
    Write-Host "    Tiến độ: $GenDir\tien_do_$Tap.log | Tiền: $LogSinh | Dừng: Ctrl+C, chạy lại đúng lệnh để làm nốt."
    $cArgs = @('-X', 'utf8', (Join-Path $Scripts 'chay_song_song.py'), '--set_type', $Tap, '--model_name', $ModelName, '--output_dir', $GenDir, '--so_luong', "$SoLuong")
    $p = Start-Process -FilePath $Py -ArgumentList $cArgs -NoNewWindow -PassThru
    $t = Get-Date
    try {
        while (-not $p.HasExited) {
            Start-Sleep -Seconds 5
            if (Test-Path $Flag) {
                Write-Host ("DỪNG: " + (Get-Content $Flag -Raw -Encoding UTF8)) -ForegroundColor Red
                & taskkill /T /F /PID $p.Id | Out-Null
                break
            }
            if (((Get-Date) - $t).TotalSeconds -ge 120) {
                $t = Get-Date
                $cuoi = Get-Content $LogSinh -Tail 1 -Encoding UTF8 -ErrorAction SilentlyContinue
                if ($cuoi) { try { $x = $cuoi | ConvertFrom-Json; Write-Host ("[tiền] đã tiêu khoảng {0:N4} USD / hạn mức {1} USD" -f [double]$x.da_tieu, $NganSachUSD) -ForegroundColor Yellow } catch {} }
            }
        }
    } finally {
        Stop-ProxyCong $PortSinh
    }
}

function Invoke-Parse {
    $dangChay = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*parse_song_song.py*' -and $_.CommandLine -like ('*' + $GenDir + '*') })
    if ($dangChay.Count -gt 0) { throw 'Đang có một lần parse DeepSeek chạy. Đợi nó xong hoặc tắt cửa sổ đó trước.' }
    if (-not (Get-NetTCPConnection -LocalPort 20128 -State Listen -ErrorAction SilentlyContinue)) {
        throw '9router trên máy chưa bật (cổng 20128). Anh bật 9router rồi chạy lại bước parse.'
    }
    Stop-ProxyCong $PortParse
    $pArgs = @('-X', 'utf8', (Join-Path $Scripts 'proxy_doi_model.py'), '--port', "$PortParse", '--upstream', 'http://127.0.0.1:20128/v1',
               '--env-file', $EnvFile, '--key-env', 'NINEROUTER_API_KEY', '--model', $ParserModel, '--log', (Join-Path $Out ("proxy_parse_" + $Tap + ".jsonl")))
    Start-Process -FilePath $Py -ArgumentList $pArgs -NoNewWindow `
        -RedirectStandardOutput (Join-Path $Out ("proxy_parse_" + $Tap + "_stdout.txt")) -RedirectStandardError (Join-Path $Out ("proxy_parse_" + $Tap + "_stderr.txt")) | Out-Null
    if (-not (Wait-Cong $PortParse)) { throw "Proxy parse không lên ở cổng $PortParse" }
    $env:OPENAI_API_BASE = "http://127.0.0.1:$PortParse/v1"
    $env:OPENAI_API_KEY  = 'proxy-thay-bang-key-that'
    try {
        Write-Host "=== PARSE ($Tap, $SoLuongParse luồng, parser $ParserModel, có chạy tiếp) ==="
        & $Py -X utf8 (Join-Path $Scripts 'parse_song_song.py') --set_type $Tap --model_name $ModelName --strategy direct --mode two-stage `
            --output_dir $GenDir --tmp_dir $TmpDir --so_luong $SoLuongParse --parser $ParserModel
        $ma = $LASTEXITCODE
    } finally { Stop-ProxyCong $PortParse }
    if ($ma -eq 0) {
        Write-Host "=== Đủ cả tập $Tap`: combination.py gốc tạo file nộp, rồi eval.py gốc chấm ==="
        Push-Location (Join-Path $Repo 'postprocess')
        try { & $Py combination.py --set_type $Tap --output_dir $GenDir --model_name $ModelName --strategy direct --mode two-stage --submission_file_dir $SubDir } finally { Pop-Location }
        if ($LASTEXITCODE -ne 0) { throw 'combination.py lỗi' }
        $sub = Join-Path $SubDir ($Tap + '_' + $ModelName + '_two-stage_submission.jsonl')
        Push-Location (Join-Path $Repo 'evaluation')
        try { & $Py eval.py --set_type $Tap --evaluation_file_path $sub 2>&1 | Tee-Object -FilePath (Join-Path $Out ('diem_' + $Tap + '.txt')) } finally { Pop-Location }
    } elseif ($ma -eq 2 -or $ma -eq 3) {
        Write-Host "Tập $Tap chưa parse đủ. Chạy lại đúng lệnh này sau để làm nốt; muốn xem điểm trước thì chạy -Buoc cham_tam."
    } else { throw "parse_song_song.py lỗi (exit $ma)" }
}

function Invoke-ChamTam {
    Write-Host "=== CHẤM TẠM ($Tap): các câu đã parse, bằng eval_score của eval.py gốc. KHÔNG gọi model ==="
    & $Py -X utf8 (Join-Path $Scripts 'cham_tam.py') --set_type $Tap --model_name $ModelName --strategy direct --mode two-stage --output_dir $GenDir
    if ($LASTEXITCODE -eq 2) { Write-Host 'Chưa có câu nào parse xong.' } elseif ($LASTEXITCODE -ne 0) { throw "cham_tam.py lỗi (exit $LASTEXITCODE)" }
}

$t0 = Get-Date
switch ($Buoc) {
    'kiem_tra' { Invoke-KiemTra }
    'sinh'     { Invoke-Sinh }
    'parse'    { Invoke-Parse }
    'cham_tam' { Invoke-ChamTam }
    'dung'     { Stop-ProxyCong $PortSinh; Stop-ProxyCong $PortParse; Write-Host 'Đã tắt proxy của script DeepSeek.' }
}
Write-Host ("Xong bước {0} ({1}) sau {2:N1} phút. Kết quả: {3}" -f $Buoc, $Tap, ((Get-Date) - $t0).TotalMinutes, $Out)
