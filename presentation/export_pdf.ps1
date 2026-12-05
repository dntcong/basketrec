# Xuat bo slide pptx sang PDF bang Microsoft PowerPoint (can cai PowerPoint tren Windows).
# Cach dung: powershell -ExecutionPolicy Bypass -File presentation/export_pdf.ps1 -InputPptx <tep.pptx> -OutputPdf <tep.pdf>
param(
    [Parameter(Mandatory = $true)][string]$InputPptx,
    [Parameter(Mandatory = $true)][string]$OutputPdf
)
$ErrorActionPreference = "Stop"
$ppSaveAsPDF = 32
$inputPath = (Resolve-Path $InputPptx).Path
$outputPath = [System.IO.Path]::GetFullPath($OutputPdf)

$app = New-Object -ComObject PowerPoint.Application
try {
    # Mo o che do chi doc, khong hien cua so
    $deck = $app.Presentations.Open($inputPath, $true, $false, $false)
    try {
        $deck.SaveAs($outputPath, $ppSaveAsPDF)
    } finally {
        $deck.Close()
    }
} finally {
    $app.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
Write-Output "PDF: $outputPath"
