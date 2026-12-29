# Opens a temporary copy of the project in its own Power BI Desktop window, refreshes the model and runs DAX queries.
# Windows that are already open are never touched: only the process started here gets closed.
param([string]$Demande, [string]$Sortie)
$ErrorActionPreference = "Stop"
$bin = "C:\Program Files\Microsoft Power BI Desktop\bin"
[void][Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.Tabular.dll")
[void][Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.AdomdClient.dll")
$d = Get-Content -Raw -Encoding utf8 $Demande | ConvertFrom-Json
$dossier = Join-Path ([IO.Path]::GetTempPath()) ("rebateguard_" + [guid]::NewGuid().ToString("N"))
Copy-Item -Recurse $d.projet $dossier
Get-ChildItem $dossier -Recurse -Directory -Force -Filter ".pbi" | Remove-Item -Recurse -Force
$fenetre = Start-Process "$bin\PBIDesktop.exe" -ArgumentList "`"$dossier\RebateGuard.pbip`"" -PassThru -WindowStyle Minimized
$espace = $null; $resultats = @()
try {
    $fin = (Get-Date).AddSeconds(90); $modele = $null
    while (-not $modele) {
        if ((Get-Date) -gt $fin) { throw "Power BI Desktop didn't load the project within 90 seconds" }
        Start-Sleep -Milliseconds 500
        $moteur = Get-CimInstance Win32_Process -Filter "Name='msmdsrv.exe' and ParentProcessId=$($fenetre.Id)"
        if (-not $moteur) { continue }
        $espace = [regex]::Match($moteur.CommandLine, '-s "([^"]+)"').Groups[1].Value
        if (-not (Test-Path "$espace\msmdsrv.port.txt")) { continue }
        $port = (Get-Content "$espace\msmdsrv.port.txt" -Encoding Unicode).Trim()
        try {
            $serveur = New-Object Microsoft.AnalysisServices.Tabular.Server
            $serveur.Connect("Data Source=localhost:$port")
            # The model is ready before the report: refreshing before it has fully opened makes Power BI Desktop fail
            $fenetre.Refresh()
            if ($fenetre.MainWindowTitle -like "RebateGuard*" -and $serveur.Databases.Count -and $serveur.Databases[0].Model.Tables.Contains("Mesures")) {
                Start-Sleep -Seconds 4
                $modele = $serveur.Databases[0].Model
            } else { $serveur.Disconnect() }
        } catch { }
    }
    # Locally the engine only knows the Windows user, so the test passes the address through CUSTOMDATA() instead
    foreach ($r in $modele.Roles) { foreach ($p in $r.TablePermissions) { if ($p.FilterExpression) { $p.FilterExpression = $p.FilterExpression.Replace("USERPRINCIPALNAME()", "CUSTOMDATA()") } } }
    foreach ($cas in $d.cas) {
        foreach ($p in $cas.parametres.PSObject.Properties) {
            $e = $modele.Expressions[$p.Name]
            $e.Expression = '"' + $p.Value + '"' + $e.Expression.Substring($e.Expression.IndexOf(" meta "))
        }
        $modele.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full)
        [void]$modele.SaveChanges()
        $faux = @(foreach ($tb in $modele.Tables) { foreach ($m in $tb.Measures) { if ($m.ErrorMessage) { "$($m.Name) : $($m.ErrorMessage)" } } })
        if ($faux) { throw ("Measures with errors: " + ($faux -join " ; ")) }
        $lot = @()
        foreach ($r in $cas.requetes) {
            $c = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port;Initial Catalog=$($serveur.Databases[0].Name);" + $r.connexion)
            try {
                $c.Open(); $cmd = $c.CreateCommand(); $cmd.CommandText = $r.dax; $lecteur = $cmd.ExecuteReader(); $lignes = New-Object Collections.ArrayList
                $noms = @(0..($lecteur.FieldCount - 1) | ForEach-Object { $lecteur.GetName($_) })
                while ($lecteur.Read()) { $v = New-Object object[] $lecteur.FieldCount; [void]$lecteur.GetValues($v); [void]$lignes.Add($v) }
                $lecteur.Close(); $lot += @{ nom = $r.nom; colonnes = $noms; lignes = $lignes }
            } catch { $lot += @{ nom = $r.nom; erreur = $_.Exception.Message } } finally { $c.Dispose() }
        }
        $resultats += @{ nom = $cas.nom; requetes = $lot }
    }
    $serveur.Disconnect()
} finally {
    if (-not $fenetre.HasExited) { Stop-Process -Id $fenetre.Id -Force; $fenetre.WaitForExit() }
    Start-Sleep -Milliseconds 800
    foreach ($x in $dossier, $(if ($espace -like "*AnalysisServicesWorkspace_*") { Split-Path $espace })) { if ($x) { Remove-Item -Recurse -Force $x -ErrorAction Ignore } }
}
ConvertTo-Json @{ cas = $resultats } -Depth 9 -Compress | Set-Content -Encoding utf8 $Sortie
