# Export the editable framework slide to PDF (for LaTeX) and PNG (preview)
# using the locally installed Microsoft PowerPoint.
param(
  [string]$Pptx = "$PSScriptRoot\..\FA26_Grp36_23i0585_23i0782_calibrated_autoscaling_benchmark\figures\fig_framework.pptx"
)
$Pptx = (Resolve-Path $Pptx).Path
$Pdf = [IO.Path]::ChangeExtension($Pptx, ".pdf")
$Png = [IO.Path]::ChangeExtension($Pptx, ".png")
$pp = New-Object -ComObject PowerPoint.Application
try {
  # Open(FileName, ReadOnly, Untitled, WithWindow)
  $pres = $pp.Presentations.Open($Pptx, -1, 0, 0)
  $pres.SaveAs($Pdf, 32)            # ppSaveAsPDF
  $pres.Slides(1).Export($Png, "PNG", 3300, 1575)
  $pres.Close()
} finally {
  $pp.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pp) | Out-Null
}
Write-Output "PDF: $Pdf"
Write-Output "PNG: $Png"
