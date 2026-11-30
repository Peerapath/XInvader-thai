param([string]$Keys = "{ENTER}")
Add-Type -AssemblyName System.Windows.Forms
$ws = New-Object -ComObject WScript.Shell
$p = Get-Process "X Invader" -ErrorAction Stop
$ws.AppActivate($p.Id) | Out-Null
Start-Sleep -Milliseconds 400
[System.Windows.Forms.SendKeys]::SendWait($Keys)
