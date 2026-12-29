# Opens the workbook in Excel, fills in the inputs, recalculates and returns the values. No workbook is modified.
param([string]$Demande, [string]$Sortie)
$ErrorActionPreference = "Stop"
$d = Get-Content -Raw -Encoding utf8 $Demande | ConvertFrom-Json
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AskToUpdateLinks = $false; $xl.AutomationSecurity = 3
$tout = @(); $version = $xl.Version
# English separators while it runs; the user's setting is restored before quitting
$reglage = @($xl.UseSystemSeparators, $xl.DecimalSeparator, $xl.ThousandsSeparator)
try {
    $xl.DecimalSeparator = "."; $xl.ThousandsSeparator = ","; $xl.UseSystemSeparators = $false
    $wb = $xl.Workbooks.Open($d.fichier, 0, $true)
    foreach ($c in $d.cas) {
        $avant = @()
        foreach ($s in $c.saisies) {
            $cel = $wb.Worksheets.Item($s.feuille).Range($s.cellule)
            $avant += , @($cel, $cel.Formula)
            if ($null -eq $s.valeur) { [void]$cel.ClearContents() } elseif ($s.valeur -is [string]) { $cel.Value2 = $s.valeur } else { $cel.Value2 = [double]$s.valeur }
        }
        $xl.CalculateFull()
        $valide = @(foreach ($s in $c.saisies) { [bool]$wb.Worksheets.Item($s.feuille).Range($s.cellule).Validation.Value })
        $feuilles = @{}
        foreach ($ws in $wb.Worksheets) {
            # Read in one block. Excel returns an error (#N/A, #VALUE!...) as an integer and a number as a decimal.
            $v = @{}; $u = $ws.UsedRange; $m = $u.Value2; $l0 = $u.Row; $c0 = $u.Column
            for ($i = 1; $i -le $m.GetLength(0); $i++) {
                for ($j = 1; $j -le $m.GetLength(1); $j++) {
                    $x = $m[$i, $j]
                    if ($null -ne $x) { $v["$([char](63 + $c0 + $j))$($l0 + $i - 1)"] = $(if ($x -is [int]) { "ERROR $x" } else { $x }) }
                }
            }
            $feuilles[$ws.Name] = $v
        }
        $tout += @{ nom = $c.nom; valide = $valide; feuilles = $feuilles }
        foreach ($a in $avant) { if ($a[1] -eq "") { [void]$a[0].ClearContents() } else { $a[0].Formula = $a[1] } }
    }
    if ($d.pdf) { $wb.ExportAsFixedFormat(0, $d.pdf) }
    $wb.Close($false)
} finally {
    $xl.DecimalSeparator = $reglage[1]; $xl.ThousandsSeparator = $reglage[2]; $xl.UseSystemSeparators = $reglage[0]
    $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
@{ version = $version; cas = $tout } | ConvertTo-Json -Depth 8 -Compress | Set-Content -Encoding utf8 $Sortie
