<#
Chạy lại ĐÚNG pipeline gốc của TravelPlanner (OSU-NLP-Group/TravelPlanner, commit 98f73a4, chế độ two-stage),
với model "travelplanner" trên server 9router của chú.

Code gốc trong D:\TravelPlanner_retry\TravelPlanner giữ nguyên, không sửa dòng nào (kiểm bằng: git -C D:\TravelPlanner_retry\TravelPlanner status).
Chỉ thêm proxy_doi_model.py (chạy ngầm trên 127.0.0.1) để:
  - đổi tên model,
  - ép stream=false,
  - gắn key,
  - cắt theo stop/max_tokens như API OpenAI làm.
Xem README.md cùng thư mục.

Các bước (theo README của bài gốc):
  setup  : tạo môi trường Python 3.11 ở D:\TravelPlanner_retry\.venv và cài requirements.txt gốc (chỉ cần làm 1 lần).
  sinh   : agents\tool_agents.py (ReAct thu thập thông tin + Planner) qua server của chú.
  parse  : postprocess\parsing.py, element_extraction.py, combination.py (bài dùng GPT-4 để parse; ở đây parse qua
           9router trên máy anh bằng gh/gpt-4o).
  cham   : evaluation\eval.py (bộ chấm chính thức).
  tat_ca : chạy lần lượt setup (nếu chưa có), sinh, parse, cham.

Bản SONG SONG có chạy tiếp (scripts\chay_song_song.py; agent, prompt, planner vẫn là code gốc, chỉ thay vòng lặp ngoài):
  kiem_tra         : nạp code gốc, dữ liệu, bộ đề và 1 agent rồi dừng. KHÔNG gọi model. Nên chạy trước một lần.
  sinh_song_song   : (MẶC ĐỊNH) setup nếu chưa có, rồi bước sinh với -SoLuong luồng (mặc định 10). Câu nào xong rồi
                     thì bỏ qua; tắt giữa chừng thì chạy lại đúng lệnh này để làm nốt.
  parse_cham       : parse rồi chấm (chạy SAU khi sinh xong cả hai tập; cần 9router trên máy đang bật).
  tat_ca_song_song : setup (nếu chưa có), sinh_song_song, parse, cham.
  dung             : tắt proxy còn sót của tập này (khi lỡ đóng cửa sổ giữa chừng).

[THÊM 29/11] Parse SONG SONG có chạy tiếp (scripts\parse_song_song.py, dùng nguyên prompt và hàm gọi model của code gốc):
  kiem_tra_parse   : đếm câu đã sinh / đã parse / cần parse rồi dừng. KHÔNG bật proxy, KHÔNG gọi model.
  parse_song_song  : parse các câu ĐÃ SINH mà chưa parse, -SoLuongParse luồng (mặc định 3), model -ParserModel (mặc định
                     gh/gpt-4o) qua 9router trên máy. Làm được khi mới sinh một phần tập, và chạy cùng lúc với bước sinh được
                     (proxy riêng ở cổng 18090/18091). Hết lượt hoặc lỗi mãi thì tự dừng; chạy lại đúng lệnh để làm nốt.
                     Khi đủ cả tập thì tự chạy combination.py và eval.py gốc (chấm).
  [THÊM 29/11] cham_tam : chấm TẠM các câu đã parse (khi tập chưa đủ), bằng hàm eval_score của eval.py gốc. KHÔNG gọi model.
                     Điểm ghi vào ket_qua\diem_tam_<tập>.txt. Xem scripts\cham_tam.py.
  Bước parse / parse_cham cũ vẫn giữ, nhưng chỉ chạy được khi đã sinh đủ cả tập, và KHÔNG được chạy lúc đang sinh
  (nó dùng chung cổng với bước sinh).

Cách chạy, mỗi tập một cửa sổ PowerShell riêng:
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_lai_goc.ps1 -Tap validation
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_lai_goc.ps1 -Tap test
Sinh xong cả hai tập thì parse + chấm:
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_lai_goc.ps1 -Buoc parse_cham -Tap validation
  powershell -ExecutionPolicy Bypass -File D:\TravelPlanner_retry\scripts\chay_lai_goc.ps1 -Buoc parse_cham -Tap test

LƯU Ý của code gốc (bản tuần tự "sinh" / "tat_ca"):
  - Chạy tuần tự từng câu và không có chế độ chạy tiếp; chạy lại sẽ làm lại từ câu 1.
  - Nếu API lỗi mãi, vòng "while True" sẽ thử lại mãi. Bản song song cũng giữ nguyên vòng này.
#>
param(
    [ValidateSet('setup', 'sinh', 'parse', 'cham', 'tat_ca', 'kiem_tra', 'sinh_song_song', 'parse_cham', 'tat_ca_song_song', 'dung',
                 'kiem_tra_parse', 'parse_song_song', 'cham_tam')] [string]$Buoc = 'sinh_song_song',     # [THÊM 29/11] 3 bước cuối
    [ValidateSet('validation', 'test')] [string]$Tap = 'validation',
    [int]$Port = 0,
    [int]$SoLuong = 10,
    [int]$SoLuongParse = 3,                 # [THÊM 29/11] số luồng của bước parse_song_song
    [string]$ParserModel = 'gh/gpt-4o'      # [THÊM 29/11] model parse qua 9router trên máy (bài gốc dùng gpt-4-1106-preview)
)
$ErrorActionPreference = 'Stop'

$Root      = 'D:\TravelPlanner_retry'
$Repo      = Join-Path $Root 'TravelPlanner'
$Venv      = Join-Path $Root '.venv'
$Py        = Join-Path $Venv 'Scripts\python.exe'
$Scripts   = Join-Path $Root 'scripts'
$EnvFile   = 'D:\claudecodetravel\.env'          # nơi anh đã lưu CHU_9ROUTER_API_KEY và NINEROUTER_API_KEY
# Code gốc chỉ dùng ChatOpenAI cho tên model có chứa 'gpt-4' (nhánh GPT-4: temperature=0, max_tokens=256, stop=['\n']).
# Proxy đổi mọi tên model thành "travelplanner" trước khi gửi đi; tên dưới đây chỉ để chọn nhánh và đặt tên khoá trong file kết quả.
$ModelName = 'travelplanner-via-gpt-4-branch'
$Out       = Join-Path $Root 'ket_qua'
$GenDir    = Join-Path $Out 'two-stage'
$TmpDir    = Join-Path $Out 'tmp'
$SubDir    = Join-Path $Out 'submission'
if ($Port -eq 0) { if ($Tap -eq 'validation') { $Port = 18080 } else { $Port = 18081 } }
# [THÊM 29/11] Cổng riêng cho bước parse_song_song, không trùng cổng bước sinh, để chạy cùng lúc mà không tắt nhầm proxy của nhau.
if ($Tap -eq 'validation') { $PortParse = 18090 } else { $PortParse = 18091 }

function Find-Python311 {
    $cands = @()
    try { $p = (& py -3.11 -c "import sys; print(sys.executable)") 2>$null; if ($p) { $cands += $p.Trim() } } catch {}
    $cands += 'C:\Program Files\Python311\python.exe'
    foreach ($c in $cands) { if ($c -and (Test-Path $c)) { return $c } }
    throw 'Không thấy Python 3.11. Cài Python 3.11 (code gốc cần tiktoken==0.4.0, chưa có bản cho Python mới hơn).'
}

function Invoke-Setup {
    if (-not (Test-Path $Py)) {
        $py311 = Find-Python311
        Write-Host "Tạo môi trường $Venv bằng $py311 ..."
        & $py311 -m venv $Venv
        if ($LASTEXITCODE -ne 0) { throw 'Tạo venv lỗi' }
    }
    & $Py -m pip install --upgrade pip
    & $Py -m pip install -r (Join-Path $Repo 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'pip install requirements.txt lỗi' }
    # requirements.txt gốc tự mâu thuẫn khi cài mới vào ngày 28/11/2026:
    #   langchain==0.1.4 buộc numpy<2, nhưng datasets mới nhất (5.x) cần pyarrow>=24, mà pyarrow>=21 lại cần numpy>=2,
    #   nên `import datasets` lỗi. Ghim các bản còn khớp, vẫn trong khoảng requirements cho phép
    #   (datasets>=4.0.0, pandas>=2.1.0). pandas giữ 2.3.3 như harness cũ: pandas 3 đổi kiểu chuỗi mặc định.
    & $Py -m pip install "datasets==4.0.0" "pyarrow<21" "pandas==2.3.3"
    if ($LASTEXITCODE -ne 0) { throw 'pip install (ghim phiên bản) lỗi' }
    & $Py -m pip check
    & $Py -c "import langchain, openai, datasets, pandas, importlib.metadata as md; print('langchain', langchain.__version__, '| openai', openai.version.VERSION, '| tiktoken', md.version('tiktoken'), '| datasets', datasets.__version__, '| pandas', pandas.__version__)"
}

function Stop-OldProxy {
    # Tắt proxy còn sót của đúng cổng này (ví dụ khi lỡ đóng cửa sổ giữa chừng). Không đụng tiến trình nào khác.
    Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*proxy_doi_model.py*' -and $_.CommandLine -like ('*--port ' + $Port + ' *') } |
        ForEach-Object { Write-Host "Tắt proxy cũ pid $($_.ProcessId) (cổng $Port)"; Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }
}

function Start-Proxy([string]$Upstream, [string]$KeyEnv, [string]$Model, [string]$LogName) {
    Stop-OldProxy
    New-Item -ItemType Directory -Force -Path $Out | Out-Null
    $log = Join-Path $Out $LogName
    $stdout = Join-Path $Out ("proxy_" + $Tap + "_stdout.txt")
    $a = @('-X', 'utf8', (Join-Path $Scripts 'proxy_doi_model.py'), '--port', "$Port", '--upstream', $Upstream, '--env-file', $EnvFile,
           '--key-env', $KeyEnv, '--model', $Model, '--log', $log)
    $p = Start-Process -FilePath $Py -ArgumentList $a -PassThru -NoNewWindow -RedirectStandardOutput $stdout -RedirectStandardError ($stdout + '.err')
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 500
        try { $c = New-Object System.Net.Sockets.TcpClient('127.0.0.1', $Port); $c.Close(); Write-Host "Proxy chạy (pid $($p.Id)): 127.0.0.1:$Port -> $Upstream, model $Model"; return $p } catch {}
        if ($p.HasExited) { break }
    }
    throw "Proxy không lên được. Xem $stdout.err"
}

function Use-Proxy {
    $env:OPENAI_API_BASE = "http://127.0.0.1:$Port/v1"    # openai==0.27 và langchain đọc biến này
    $env:OPENAI_API_KEY  = 'proxy-thay-bang-key-that'      # code gốc bắt buộc có biến này; proxy tự gắn key thật
}

function Invoke-Sinh {
    $p = Start-Proxy 'http://159.223.34.167:20128/v1' 'CHU_9ROUTER_API_KEY' 'travelplanner' ("proxy_sinh_" + $Tap + ".jsonl")
    try {
        Use-Proxy
        Write-Host "=== SINH ($Tap): agents\tool_agents.py --model_name $ModelName -> $GenDir ==="
        Push-Location (Join-Path $Repo 'agents')
        try { & $Py tool_agents.py --set_type $Tap --output_dir $GenDir --model_name $ModelName } finally { Pop-Location }
        if ($LASTEXITCODE -ne 0) { throw "tool_agents.py lỗi (exit $LASTEXITCODE)" }
    } finally { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
}

function Invoke-KiemTra {
    # Không bật proxy và không gọi model: chỉ nạp code gốc, dữ liệu, bộ đề và tạo 1 agent.
    Use-Proxy
    Write-Host "=== KIỂM TRA ($Tap): nạp code gốc + dữ liệu + bộ đề, KHÔNG gọi model ==="
    & $Py -X utf8 (Join-Path $Scripts 'chay_song_song.py') --set_type $Tap --model_name $ModelName --output_dir $GenDir --kiem_tra
    if ($LASTEXITCODE -ne 0) { throw "kiem_tra lỗi (exit $LASTEXITCODE)" }
}

function Invoke-SinhSongSong {
    $p = Start-Proxy 'http://159.223.34.167:20128/v1' 'CHU_9ROUTER_API_KEY' 'travelplanner' ("proxy_sinh_" + $Tap + ".jsonl")
    try {
        Use-Proxy
        Write-Host "=== SINH SONG SONG ($Tap, $SoLuong luồng, có chạy tiếp) -> $GenDir ==="
        Write-Host "    Tiến độ: $GenDir\tien_do_$Tap.log | Muốn dừng: Ctrl+C, chạy lại đúng lệnh này để làm nốt."
        & $Py -X utf8 (Join-Path $Scripts 'chay_song_song.py') --set_type $Tap --model_name $ModelName --output_dir $GenDir --so_luong $SoLuong
        if ($LASTEXITCODE -ne 0) { throw "chay_song_song.py lỗi (exit $LASTEXITCODE)" }
    } finally { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
}

function Invoke-Parse {
    $p = Start-Proxy 'http://127.0.0.1:20128/v1' 'NINEROUTER_API_KEY' 'gh/gpt-4o' ("proxy_parse_" + $Tap + ".jsonl")
    try {
        Use-Proxy
        New-Item -ItemType Directory -Force -Path $TmpDir, $SubDir | Out-Null
        Push-Location (Join-Path $Repo 'postprocess')
        try {
            Write-Host "=== PARSE ($Tap): parsing.py ==="
            & $Py parsing.py --set_type $Tap --output_dir $GenDir --model_name $ModelName --strategy direct --mode two-stage --tmp_dir $TmpDir
            if ($LASTEXITCODE -ne 0) { throw 'parsing.py lỗi' }
            Write-Host "=== PARSE ($Tap): element_extraction.py ==="
            & $Py element_extraction.py --set_type $Tap --output_dir $GenDir --model_name $ModelName --strategy direct --mode two-stage --tmp_dir $TmpDir
            if ($LASTEXITCODE -ne 0) { throw 'element_extraction.py lỗi' }
            Write-Host "=== PARSE ($Tap): combination.py ==="
            & $Py combination.py --set_type $Tap --output_dir $GenDir --model_name $ModelName --strategy direct --mode two-stage --submission_file_dir $SubDir
            if ($LASTEXITCODE -ne 0) { throw 'combination.py lỗi' }
        } finally { Pop-Location }
    } finally { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue }
}

function Stop-ProxyCong([int]$Cong) {
    # [THÊM 29/11] Như Stop-OldProxy nhưng cho cổng bất kỳ. Tắt cả hai tiến trình python (venv tách thành 2) của proxy cổng này.
    Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*proxy_doi_model.py*' -and $_.CommandLine -like ('*--port ' + $Cong + ' *') } |
        ForEach-Object { Write-Host "Tắt proxy pid $($_.ProcessId) (cổng $Cong)"; Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }
}

function Start-ProxyCong([int]$Cong, [string]$Upstream, [string]$KeyEnv, [string]$Model, [string]$LogName) {
    # [THÊM 29/11] Như Start-Proxy nhưng chạy ở cổng $Cong, và ghi stdout ra file riêng theo cổng
    # (để không tranh file với proxy của bước sinh nếu hai bước chạy cùng lúc).
    Stop-ProxyCong $Cong
    New-Item -ItemType Directory -Force -Path $Out | Out-Null
    $log = Join-Path $Out $LogName
    $stdout = Join-Path $Out ("proxy_" + $Tap + "_" + $Cong + "_stdout.txt")
    $a = @('-X', 'utf8', (Join-Path $Scripts 'proxy_doi_model.py'), '--port', "$Cong", '--upstream', $Upstream, '--env-file', $EnvFile,
           '--key-env', $KeyEnv, '--model', $Model, '--log', $log)
    $p = Start-Process -FilePath $Py -ArgumentList $a -PassThru -NoNewWindow -RedirectStandardOutput $stdout -RedirectStandardError ($stdout + '.err')
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 500
        try { $c = New-Object System.Net.Sockets.TcpClient('127.0.0.1', $Cong); $c.Close(); Write-Host "Proxy chạy (pid $($p.Id)): 127.0.0.1:$Cong -> $Upstream, model $Model"; return $p } catch {}
        if ($p.HasExited) { break }
    }
    throw "Proxy không lên được. Xem $stdout.err"
}

function Invoke-ParseSongSong([switch]$KiemTra) {
    # [THÊM 29/11] Parse song song có chạy tiếp; làm được khi mới sinh một phần tập. Xem scripts\parse_song_song.py.
    $dangChay = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like '*parse_song_song.py*' -and $_.CommandLine -like ('*--set_type ' + $Tap + ' *') })
    if ($dangChay.Count -gt 0) { throw "Đang có một lần parse tập $Tap chạy (pid $(($dangChay | ForEach-Object { $_.ProcessId }) -join ', ')). Đợi nó xong hoặc tắt cửa sổ đó trước." }
    New-Item -ItemType Directory -Force -Path $TmpDir, $SubDir | Out-Null
    $a = @('-X', 'utf8', (Join-Path $Scripts 'parse_song_song.py'), '--set_type', $Tap, '--model_name', $ModelName, '--strategy', 'direct',
           '--mode', 'two-stage', '--output_dir', $GenDir, '--tmp_dir', $TmpDir, '--so_luong', "$SoLuongParse", '--parser', $ParserModel)
    $env:OPENAI_API_BASE = "http://127.0.0.1:$PortParse/v1"    # openai==0.27 đọc biến này
    $env:OPENAI_API_KEY  = 'proxy-thay-bang-key-that'           # code gốc bắt buộc có biến này; proxy tự gắn key thật
    if ($KiemTra) {
        Write-Host "=== KIỂM TRA PARSE ($Tap): KHÔNG bật proxy, KHÔNG gọi model ==="
        & $Py @a --kiem_tra
        if ($LASTEXITCODE -ne 0) { throw "kiem_tra_parse lỗi (exit $LASTEXITCODE)" }
        return
    }
    $p = Start-ProxyCong $PortParse 'http://127.0.0.1:20128/v1' 'NINEROUTER_API_KEY' $ParserModel ("proxy_parse_" + $Tap + ".jsonl")
    try {
        Write-Host "=== PARSE SONG SONG ($Tap, $SoLuongParse luồng, parser $ParserModel, có chạy tiếp) ==="
        Write-Host "    Tiến độ: $GenDir\tien_do_parse_$Tap.log | Muốn dừng: Ctrl+C, chạy lại đúng lệnh này để làm nốt."
        & $Py @a
        $ma = $LASTEXITCODE
    } finally { Stop-ProxyCong $PortParse }
    if ($ma -eq 0) {
        Write-Host "=== Đủ cả tập $Tap`: combination.py gốc tạo file nộp, rồi chấm ==="
        Push-Location (Join-Path $Repo 'postprocess')
        try { & $Py combination.py --set_type $Tap --output_dir $GenDir --model_name $ModelName --strategy direct --mode two-stage --submission_file_dir $SubDir } finally { Pop-Location }
        if ($LASTEXITCODE -ne 0) { throw 'combination.py lỗi' }
        Invoke-Cham
    } elseif ($ma -eq 2 -or $ma -eq 3) {
        if ($ma -eq 3) {
            # Lỗi thật do 9router trả về (openai 0.27 báo sai tên lỗi khi 9router trả lỗi dạng chuỗi, vd 401).
            $logParse = Join-Path $Out ("proxy_parse_" + $Tap + ".jsonl")
            $cuoi = Get-Content $logParse -Tail 200 -Encoding UTF8 -ErrorAction SilentlyContinue | ForEach-Object { try { $_ | ConvertFrom-Json } catch {} } |
                Where-Object { $_.http -ne 200 } | Select-Object -Last 1
            if ($cuoi) { Write-Host "Lỗi cuối 9router trả về ($($cuoi.t)): HTTP $($cuoi.http) $([string]$cuoi.loi)" }
        }
        Write-Host "Tập $Tap chưa parse đủ (xem dòng HẾT ở trên). Chạy lại đúng lệnh này sau (khi sinh thêm, hoặc hết giới hạn lượt) để làm nốt; đủ cả tập thì script tự tạo file nộp và chấm."
    } else { throw "parse_song_song.py lỗi (exit $ma)" }
}

function Invoke-ChamTam {
    # [THÊM 29/11] Chấm tạm các câu đã parse; eval.py gốc chỉ chấm được khi đủ cả tập. Xem scripts\cham_tam.py.
    Write-Host "=== CHẤM TẠM ($Tap): các câu đã parse, bằng eval_score của eval.py gốc. KHÔNG gọi model ==="
    & $Py -X utf8 (Join-Path $Scripts 'cham_tam.py') --set_type $Tap --model_name $ModelName --strategy direct --mode two-stage --output_dir $GenDir
    if ($LASTEXITCODE -eq 2) { Write-Host "Chưa có câu nào của tập $Tap parse xong. Chạy -Buoc parse_song_song trước." }
    elseif ($LASTEXITCODE -ne 0) { throw "cham_tam.py lỗi (exit $LASTEXITCODE)" }
}

function Invoke-Cham {
    $sub = Join-Path $SubDir ($Tap + '_' + $ModelName + '_two-stage_submission.jsonl')
    if (-not (Test-Path $sub)) { throw "Chưa có $sub, hãy chạy bước parse trước." }
    Write-Host "=== CHẤM ($Tap): evaluation\eval.py ==="
    Push-Location (Join-Path $Repo 'evaluation')
    try { & $Py eval.py --set_type $Tap --evaluation_file_path $sub 2>&1 | Tee-Object -FilePath (Join-Path $Out ('diem_' + $Tap + '.txt')) } finally { Pop-Location }
}

$t0 = Get-Date
switch ($Buoc) {
    'setup'  { Invoke-Setup }
    'sinh'   { Invoke-Sinh }
    'parse'  { Invoke-Parse }
    'cham'   { Invoke-Cham }
    'tat_ca' { if (-not (Test-Path $Py)) { Invoke-Setup }; Invoke-Sinh; Invoke-Parse; Invoke-Cham }
    'kiem_tra' { if (-not (Test-Path $Py)) { Invoke-Setup }; Invoke-KiemTra }
    'sinh_song_song' { if (-not (Test-Path $Py)) { Invoke-Setup }; Invoke-SinhSongSong }
    'parse_cham' { Invoke-Parse; Invoke-Cham }
    'tat_ca_song_song' { if (-not (Test-Path $Py)) { Invoke-Setup }; Invoke-SinhSongSong; Invoke-Parse; Invoke-Cham }
    'dung' { Stop-OldProxy; Stop-ProxyCong $PortParse }       # [THÊM 29/11] tắt cả proxy của bước parse_song_song
    'kiem_tra_parse' { Invoke-ParseSongSong -KiemTra }        # [THÊM 29/11]
    'parse_song_song' { Invoke-ParseSongSong }                # [THÊM 29/11]
    'cham_tam' { Invoke-ChamTam }                             # [THÊM 29/11]
}
Write-Host ("Xong bước {0} ({1}) sau {2:N1} phút. Kết quả: {3}" -f $Buoc, $Tap, ((Get-Date) - $t0).TotalMinutes, $Out)
