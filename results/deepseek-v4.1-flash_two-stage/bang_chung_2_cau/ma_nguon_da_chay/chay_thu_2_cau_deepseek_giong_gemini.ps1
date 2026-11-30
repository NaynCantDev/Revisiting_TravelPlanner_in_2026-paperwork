<#
Chạy THỬ 2 câu validation với DeepSeek V4.1 Flash bằng ĐÚNG các script của lượt Gemini, chỉ đổi API, để làm bằng chứng.
Viết ngày 30/11/2026. File MỚI; chay_lai_goc.ps1, proxy_doi_model.py, chay_song_song.py giữ nguyên, không sửa.

Giống hệt bước sinh của lượt Gemini (chay_lai_goc.ps1, hàm Invoke-SinhSongSong):
  - proxy_doi_model.py bật như Start-Proxy (đổi tên model, ép stream=false, gắn key, cắt ở stop '\n' và 256 token ở máy);
  - OPENAI_API_BASE / OPENAI_API_KEY đặt như Use-Proxy;
  - chay_song_song.py --set_type validation --model_name <tên có chữ gpt-4> --output_dir ... --so_luong ...
    (code gốc commit 98f73a4, nhánh GPT-4: temperature 0, max_tokens 256, stop '\n').
Chỉ đổi phần API:
  - upstream: server 9router của chú  ->  OpenRouter (https://openrouter.ai/api/v1)
  - key:      CHU_9ROUTER_API_KEY     ->  CHU_DEEPSEEK_API_KEY
  - model:    travelplanner           ->  deepseek/deepseek-v4.1-flash-1017 (mức suy nghĩ mặc định, không ghim nhà cung cấp)
  - tên model đưa vào code gốc: travelplanner-via-gpt-4-branch -> deepseek-v4.1-flash-via-gpt-4-branch (vẫn nhánh GPT-4)
Thêm để có bằng chứng: scripts\ghi_nguyen_van.py đứng giữa proxy và OpenRouter, ghi nguyên văn từng lời gọi (prompt và câu
trả lời), không ghi key. Chạy 2 kiểu:
  A (A_dung_script_gemini)    : chuyển nguyên body lên OpenRouter = đúng "chỉ đổi API".
  B (B_dieu_kien_nhu_9router) : bỏ stop và max_tokens trước khi gửi, vì ở lượt Gemini 9router bỏ qua 2 trường này
                                (OpenRouter thì làm theo). Proxy vẫn cắt ở máy như lượt Gemini.
Chỉ chạy các câu -Cau (mặc định 1 và 81): các câu khác được đánh dấu BO_QUA trong thư mục kết quả riêng để chay_song_song.py
bỏ qua. Kết quả ở D:\TravelPlanner_retry\ket_qua_deepseek\bang_chung_2_cau\ (chạy lại thì bản cũ được đổi tên, không xoá).
Xong thì tạo BAO_CAO_BANG_CHUNG.html: bài báo gốc nói gì, code gốc làm gì, từng lời gọi DeepSeek trả gì, code gốc nhận gì.
Mỗi kiểu tự dừng nếu quá -PhutToiDa phút hoặc OpenRouter trả lỗi 5 lần liên tiếp (code gốc thử lại mãi khi API lỗi).

Cách chạy:
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_thu_2_cau_deepseek_giong_gemini.ps1
#>
param(
    [string]$Cau = '1,81',
    [string]$Kieu = 'A,B',
    [int]$PhutToiDa = 20,
    # 4 tham số dưới chỉ để kiểm script bằng server giả (không tốn tiền). Chạy thật thì để mặc định.
    [string]$ThuMucKetQua = 'D:\TravelPlanner_retry\ket_qua_deepseek\bang_chung_2_cau',
    [string]$Upstream = 'https://openrouter.ai/api/v1',
    [string]$EnvFile = 'D:\claudecodetravel\.env',
    [string]$KeyEnv = 'CHU_DEEPSEEK_API_KEY'
)
$ErrorActionPreference = 'Stop'
$Root      = 'D:\TravelPlanner_retry'
$Repo      = Join-Path $Root 'TravelPlanner'
$Py        = Join-Path $Root '.venv\Scripts\python.exe'
$Scripts   = Join-Path $Root 'scripts'
$ModelName = 'deepseek-v4.1-flash-via-gpt-4-branch'     # lượt Gemini: 'travelplanner-via-gpt-4-branch'
$ModelThat = 'deepseek/deepseek-v4.1-flash-1017'         # lượt Gemini: 'travelplanner'
$PortProxy = 18110
$PortGhi   = 18111
$TenKieu   = @{ 'A' = @('A_dung_script_gemini', 'nguyen_ban'); 'B' = @('B_dieu_kien_nhu_9router', 'nhu_9router') }
$CacCau    = @($Cau -split ',' | ForEach-Object { [int]$_.Trim() })
$CacKieu   = @($Kieu -split ',' | ForEach-Object { $_.Trim().ToUpper() })

function Stop-Cong([int]$Cong) {
    Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { ($_.CommandLine -like '*proxy_doi_model.py*' -or $_.CommandLine -like '*ghi_nguyen_van.py*') -and $_.CommandLine -like ("*--port " + $Cong + " *") } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

function Wait-Cong([int]$Cong) {
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 500
        try { $c = New-Object System.Net.Sockets.TcpClient('127.0.0.1', $Cong); $c.Close(); return $true } catch {}
    }
    return $false
}

function Get-TienKey {
    $s = & $Py -X utf8 -c @"
import requests
from dotenv import dotenv_values
k = (dotenv_values(r'$EnvFile').get('$KeyEnv') or '').strip()
try:
    print((requests.get('$Upstream'.rstrip('/') + '/key', headers={'Authorization': 'Bearer ' + k}, timeout=30).json().get('data') or {}).get('usage', ''))
except Exception:
    print('')
"@
    return "$s".Trim()
}

$t0 = Get-Date
$BatDau = $t0.ToString('dd/MM/yyyy HH:mm:ss')
Write-Host ('=' * 100)
Write-Host "CHẠY THỬ $($CacCau.Count) CÂU ($Cau) - DeepSeek V4.1 Flash qua OpenRouter - ĐÚNG script lượt Gemini, chỉ đổi API"
Write-Host "Kiểu: $($CacKieu -join ', ')  (A = gửi nguyên stop/max_tokens; B = bỏ stop/max_tokens như 9router)  |  Kết quả: $ThuMucKetQua"
Write-Host ('=' * 100)
if (Test-Path $ThuMucKetQua) {
    $cu = $ThuMucKetQua + '_cu_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
    Rename-Item $ThuMucKetQua (Split-Path $cu -Leaf)
    Write-Host "Lượt trước được giữ ở $cu (đổi tên, không xoá)."
}
New-Item -ItemType Directory -Force -Path $ThuMucKetQua | Out-Null
$Commit = (& git -C $Repo rev-parse HEAD).Trim()
$GitStatus = ((& git -C $Repo status --short) -join '; ')
if (-not $GitStatus) { $GitStatus = '(sạch)' }                 # PowerShell 5.1 bỏ mất tham số rỗng khi gọi chương trình ngoài
$TienTruoc = Get-TienKey
if (-not $TienTruoc) { $TienTruoc = 'khong_doc_duoc' }
Write-Host "Code gốc: commit $Commit | git status: $GitStatus | key OpenRouter đã tiêu trước khi chạy: $TienTruoc USD"

foreach ($k in $CacKieu) {
    if (-not $TenKieu.ContainsKey($k)) { throw "Kiểu $k không có (chỉ A, B)" }
    $ten = $TenKieu[$k][0]; $kieuGhi = $TenKieu[$k][1]
    $DirK = Join-Path $ThuMucKetQua $ten
    $Gen  = Join-Path $DirK 'two-stage'
    $Val  = Join-Path $Gen 'validation'
    New-Item -ItemType Directory -Force -Path $Val | Out-Null
    $key = $ModelName + '_two-stage_results'
    for ($n = 1; $n -le 180; $n++) {
        if ($CacCau -notcontains $n) {
            [IO.File]::WriteAllText((Join-Path $Val "generated_plan_$n.json"), ('[{"' + $key + '": "BO_QUA: luot chay thu chi chay cac cau ' + $Cau + '"}]'))
        }
    }
    Write-Host ''
    Write-Host ('#' * 100) -ForegroundColor Cyan
    Write-Host "KIỂU $k ($ten): $(if ($k -eq 'A') { 'gửi NGUYÊN body lên OpenRouter' } else { 'bỏ stop và max_tokens trước khi gửi, như 9router' })" -ForegroundColor Cyan
    Write-Host ('#' * 100) -ForegroundColor Cyan
    Stop-Cong $PortGhi; Stop-Cong $PortProxy
    $LogGhi = Join-Path $DirK 'ghi_nguyen_van.jsonl'
    $g = Start-Process -FilePath $Py -NoNewWindow -PassThru -RedirectStandardOutput (Join-Path $DirK 'ghi_stdout.txt') -RedirectStandardError (Join-Path $DirK 'ghi_stderr.txt') `
         -ArgumentList @('-X', 'utf8', (Join-Path $Scripts 'ghi_nguyen_van.py'), '--port', "$PortGhi", '--upstream', $Upstream, '--kieu', $kieuGhi, '--log', $LogGhi)
    if (-not (Wait-Cong $PortGhi)) { throw "Trạm ghi không lên; xem $DirK\ghi_stderr.txt" }
    # Bật proxy y như Start-Proxy của chay_lai_goc.ps1; chỉ khác upstream / key / model.
    $p = Start-Process -FilePath $Py -NoNewWindow -PassThru -RedirectStandardOutput (Join-Path $DirK 'proxy_stdout.txt') -RedirectStandardError (Join-Path $DirK 'proxy_stdout.txt.err') `
         -ArgumentList @('-X', 'utf8', (Join-Path $Scripts 'proxy_doi_model.py'), '--port', "$PortProxy", '--upstream', "http://127.0.0.1:$PortGhi",
                         '--env-file', $EnvFile, '--key-env', $KeyEnv, '--model', $ModelThat, '--log', (Join-Path $DirK 'proxy_sinh_validation.jsonl'))
    if (-not (Wait-Cong $PortProxy)) { Stop-Cong $PortGhi; throw "Proxy không lên; xem $DirK\proxy_stdout.txt.err" }
    Write-Host "Proxy (proxy_doi_model.py) 127.0.0.1:$PortProxy -> trạm ghi 127.0.0.1:$PortGhi -> $Upstream | model $ModelThat"
    $env:OPENAI_API_BASE = "http://127.0.0.1:$PortProxy/v1"    # như Use-Proxy của chay_lai_goc.ps1
    $env:OPENAI_API_KEY  = 'proxy-thay-bang-key-that'
    $c = Start-Process -FilePath $Py -NoNewWindow -PassThru `
         -ArgumentList @('-X', 'utf8', (Join-Path $Scripts 'chay_song_song.py'), '--set_type', 'validation', '--model_name', $ModelName, '--output_dir', $Gen, '--so_luong', "$($CacCau.Count)")
    $tk = Get-Date
    try {
        while (-not $c.HasExited) {
            Start-Sleep -Seconds 5
            if (((Get-Date) - $tk).TotalMinutes -ge $PhutToiDa) {
                Write-Host "DỪNG kiểu $k`: quá $PhutToiDa phút." -ForegroundColor Red
                & taskkill /T /F /PID $c.Id | Out-Null; break
            }
            if (Test-Path $LogGhi) {
                $cuoi = @(Get-Content $LogGhi -Tail 5 -Encoding UTF8 | ForEach-Object { try { ($_ | ConvertFrom-Json).http } catch { 0 } })
                if ($cuoi.Count -ge 5 -and @($cuoi | Where-Object { $_ -ne 200 }).Count -eq 5) {
                    Write-Host "DỪNG kiểu $k`: OpenRouter trả lỗi 5 lần liên tiếp (xem $LogGhi)." -ForegroundColor Red
                    & taskkill /T /F /PID $c.Id | Out-Null; break
                }
            }
        }
    } finally {
        Stop-Cong $PortProxy; Stop-Cong $PortGhi
    }
}

$TienSau = Get-TienKey
if (-not $TienSau) { $TienSau = 'khong_doc_duoc' }
$KetThuc = (Get-Date).ToString('dd/MM/yyyy HH:mm:ss')
Write-Host ''
& $Py -X utf8 (Join-Path $Scripts 'bao_cao_bang_chung_2_cau.py') --goc $ThuMucKetQua --cau $Cau --kieu ($CacKieu -join ',') --model_name $ModelName `
    --repo $Repo --commit $Commit --git_status $GitStatus --tien_truoc $TienTruoc --tien_sau $TienSau --bat_dau $BatDau --ket_thuc $KetThuc `
    --lenh 'powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_thu_2_cau_deepseek_giong_gemini.ps1'
Write-Host ("Xong sau {0:N1} phút. Tiền lượt này: {1} -> {2} USD. Mở báo cáo: {3}" -f ((Get-Date) - $t0).TotalMinutes, $TienTruoc, $TienSau, (Join-Path $ThuMucKetQua 'BAO_CAO_BANG_CHUNG.html'))
