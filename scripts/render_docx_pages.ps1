param(
    [Parameter(Mandatory = $true)]
    [string]$InputDocx,

    [Parameter(Mandatory = $true)]
    [string]$OutputDirectory
)

$ErrorActionPreference = 'Stop'
$inputPath = (Resolve-Path $InputDocx).Path
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$outputPath = (Resolve-Path $OutputDirectory).Path

$word = $null
$document = $null
$powerPoint = $null
$presentation = $null

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($inputPath)
    $pageCount = $document.ComputeStatistics(2)

    $powerPoint = New-Object -ComObject PowerPoint.Application
    $presentation = $powerPoint.Presentations.Add($false)
    $presentation.PageSetup.SlideWidth = 595
    $presentation.PageSetup.SlideHeight = 842

    for ($page = 1; $page -le $pageCount; $page++) {
        Write-Output ("rendering page {0}/{1}" -f $page, $pageCount)
        $startRange = $document.GoTo(1, 1, $page)
        $startPosition = $startRange.Start
        if ($page -lt $pageCount) {
            $nextRange = $document.GoTo(1, 1, $page + 1)
            $endPosition = $nextRange.Start - 1
        }
        else {
            $endPosition = $document.Content.End - 1
        }

        $pageRange = $document.Range($startPosition, $endPosition)
        $pageRange.Select()
        $word.Selection.CopyAsPicture()
        Start-Sleep -Milliseconds 900

        $slide = $presentation.Slides.Add($presentation.Slides.Count + 1, 12)
        try {
            $shapeRange = $slide.Shapes.PasteSpecial(2)
        }
        catch {
            Start-Sleep -Milliseconds 600
            $shapeRange = $slide.Shapes.Paste()
        }
        if ($shapeRange.Count -gt 1) {
            $shape = $shapeRange.Group()
        }
        else {
            $shape = $shapeRange.Item(1)
        }
        $shape.LockAspectRatio = -1

        $maximumWidth = 535.0
        $maximumHeight = 762.0
        $scale = [Math]::Min($maximumWidth / $shape.Width, $maximumHeight / $shape.Height)
        $shape.Width = $shape.Width * $scale
        $shape.Left = (595 - $shape.Width) / 2
        $shape.Top = 40

        $filename = Join-Path $outputPath ("page-{0}.png" -f $page)
        $slide.Export($filename, 'PNG', 1240, 1754)
    }

    Write-Output "pages=$pageCount"
}
finally {
    if ($presentation -ne $null) {
        $presentation.Close()
    }
    if ($powerPoint -ne $null) {
        $powerPoint.Quit()
    }
    if ($document -ne $null) {
        $document.Close($false)
    }
    if ($word -ne $null) {
        $word.Quit()
    }
}
