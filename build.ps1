$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    $icons = @()
    if (Test-Path .\sets) { $icons = @(Get-ChildItem -LiteralPath .\sets -Filter '*.png' -File) }
    if ($icons.Count -lt 13) {Write-Warning 'Some optional set icons are missing.'}
    $resources = foreach ($file in $icons) { "/resource:$($file.FullName),sets.$($file.Name)" }
    & "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /define:DEVELOPER /target:winexe /out:MHO_Helper.exe @resources Capture.cs Overlay.cs
    if ($LASTEXITCODE -ne 0) {throw 'Build failed'}
} finally { Pop-Location }
