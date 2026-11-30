param([string]$Key = "A", [int]$Ms = 500)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class K { [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, int flags, int extra);
[DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint type); }
"@
$ws = New-Object -ComObject WScript.Shell
$ws.AppActivate((Get-Process "X Invader").Id) | Out-Null
Start-Sleep -Milliseconds 200
$vk = [byte][char]$Key.ToUpper()
$sc = [byte][K]::MapVirtualKey($vk, 0)
[K]::keybd_event($vk, $sc, 0, 0)
Start-Sleep -Milliseconds $Ms
[K]::keybd_event($vk, $sc, 2, 0)
