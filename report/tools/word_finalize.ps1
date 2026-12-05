# Cap nhat moi truong (muc luc, danh muc hinh/bang, so thu tu) bang Microsoft Word,
# luu file .docx da cap nhat va xuat PDF. In ra so trang dang PAGES=<n>.
param(
    [Parameter(Mandatory = $true)][string]$InputDocx,
    [Parameter(Mandatory = $true)][string]$OutputDocx,
    [Parameter(Mandatory = $true)][string]$OutputPdf
)
$ErrorActionPreference = 'Stop'

function Get-FullPath([string]$path) {
    if ([System.IO.Path]::IsPathRooted($path)) { return [System.IO.Path]::GetFullPath($path) }
    return [System.IO.Path]::GetFullPath((Join-Path (Get-Location).Path $path))
}

$inPath = Get-FullPath $InputDocx
$outDocx = Get-FullPath $OutputDocx
$outPdf = Get-FullPath $OutputPdf

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($inPath, $false, $false)
    # Cap nhat hai vong: vong dau tinh so thu tu va mau, vong sau cap nhat so trang cua muc luc
    for ($round = 0; $round -lt 2; $round++) {
        $doc.Fields.Update() | Out-Null
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
        foreach ($sec in $doc.Sections) {
            foreach ($footer in $sec.Footers) { $footer.Range.Fields.Update() | Out-Null }
        }
        $doc.Repaginate()
    }
    $pages = $doc.ComputeStatistics(2)
    # 16 = wdFormatXMLDocument, 17 = wdExportFormatPDF
    $doc.SaveAs2($outDocx, 16)
    $doc.ExportAsFixedFormat($outPdf, 17)
    Write-Output "PAGES=$pages"
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
