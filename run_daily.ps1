# Daily extract: run both loaders with their rolling window and append the output to a log.


Set-Location $PSScriptRoot                      # run from the repo root, wherever the task starts
$python = ".\.venv\Scripts\python.exe"          # the project's own Python, no activation needed
$log = "logs\run_daily.log"
New-Item -ItemType Directory -Force logs | Out-Null

"===== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') =====" | Out-File -Append -Encoding utf8 $log
& $python extract\octopus_prices.py 2>&1 | Out-File -Append -Encoding utf8 $log
& $python extract\weather.py 2>&1 | Out-File -Append -Encoding utf8 $log