# Guarda una copia independiente en la carpeta autorizada por Eddy.
# No modifica la referencia conjunta ni pide claves de GitHub.
param(
    [string]$ProjectDestination = 'C:\Users\PC\Documents\COMMALAGA-SEVILLA\COMMALAGA-DEMO-COMPLETO'
)
$ErrorActionPreference = 'Stop'
$RepositoryUrl = 'https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO.git'
if (Test-Path -LiteralPath $ProjectDestination) {
    if (Get-ChildItem -LiteralPath $ProjectDestination -Force | Select-Object -First 1) {
        throw 'El destino ya contiene archivos. Se detiene para conservarlos.'
    }
}
$ParentFolder = Split-Path -Parent $ProjectDestination
New-Item -ItemType Directory -Path $ParentFolder -Force | Out-Null
$GitCommand = Get-Command git -ErrorAction SilentlyContinue
if ($GitCommand) {
    & git clone $RepositoryUrl $ProjectDestination
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo clonar el repositorio.' }
} else {
    $TemporaryFolder = Join-Path ([System.IO.Path]::GetTempPath()) ('commalaga-' + [guid]::NewGuid().ToString())
    New-Item -ItemType Directory -Path $TemporaryFolder | Out-Null
    $Archive = Join-Path $TemporaryFolder 'main.zip'
    Invoke-WebRequest 'https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/archive/refs/heads/main.zip' -OutFile $Archive
    Expand-Archive -LiteralPath $Archive -DestinationPath $TemporaryFolder
    $ExtractedFolder = Join-Path $TemporaryFolder 'COMMALAGA-DEMO-COMPLETO-main'
    if (-not (Test-Path (Join-Path $ExtractedFolder 'streamlit_app.py'))) {
        throw 'La descarga no contiene la aplicacion esperada. No se copia.'
    }
    New-Item -ItemType Directory -Path $ProjectDestination -Force | Out-Null
    Get-ChildItem -LiteralPath $ExtractedFolder -Force | Copy-Item -Destination $ProjectDestination -Recurse
    Remove-Item -LiteralPath $TemporaryFolder -Recurse
    Write-Host 'Copia ZIP preparada. Git es necesario para consultar ramas e historial.'
}
Write-Host "Proyecto guardado en $ProjectDestination"
Start-Process (Join-Path $ProjectDestination 'EMPEZAR-AQUI.html')
