param([string]$Docx = "report\AI_Study_Scheduler_Final_Report.docx")
$in = (Resolve-Path $Docx).Path
$out = [System.IO.Path]::ChangeExtension($in, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($in, $false, $true)
    $doc.ExportAsFixedFormat($out, 17)   # 17 = wdExportFormatPDF
    $pages = $doc.ComputeStatistics(2)   # 2 = wdStatisticPages
    $doc.Close($false)
    try { Copy-Item $out -Destination "AI_Study_Scheduler_Final_Report.pdf" -Force } catch {}
    "pdf: $out ($pages pages)"
} finally {
    $word.Quit()
}
