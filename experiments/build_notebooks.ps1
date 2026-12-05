# Chuyen script jupytext (src/*.py) sang notebook .ipynb va chay toan bo, luu ket qua vao file .ipynb.
# Che do full ghi vao <ten>.ipynb (ban nop kem ket qua); che do khac ghi vao <ten>.<che do>.ipynb de khong de ban full.
# Cach dung: powershell -File experiments/build_notebooks.ps1 [-RunProfile full|quick] [-Notebooks 01_basketrec_experiments]
param(
    [string]$RunProfile = "full",
    [string[]]$Notebooks = @("01_basketrec_experiments")
)
$ErrorActionPreference = 'Stop'
$expDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $expDir "..\.venv\Scripts\python.exe"
Push-Location $expDir
try {
    $env:BASKETREC_PROFILE = $RunProfile
    foreach ($nb in $Notebooks) {
        $out = if ($RunProfile -eq "full") { "$nb.ipynb" } else { "$nb.$RunProfile.ipynb" }
        & $python -m jupytext --to ipynb --output $out "src\$nb.py"
        if ($LASTEXITCODE -ne 0) { throw "jupytext lỗi với $nb" }
        & $python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 $out
        if ($LASTEXITCODE -ne 0) { throw "nbconvert lỗi với $nb" }
        Write-Output "Đã chạy xong $out ($RunProfile)"
    }
}
finally {
    Pop-Location
}
