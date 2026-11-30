param([int]$X, [int]$Y)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class M { [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
[DllImport("user32.dll")] public static extern void mouse_event(int f,int x,int y,int d,int e);
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
"@
[M]::SetProcessDPIAware() | Out-Null
$ws = New-Object -ComObject WScript.Shell
$ws.AppActivate((Get-Process "X Invader").Id) | Out-Null
Start-Sleep -Milliseconds 300
[M]::SetCursorPos($X,$Y); Start-Sleep -Milliseconds 100
[M]::mouse_event(2,0,0,0,0); Start-Sleep -Milliseconds 60; [M]::mouse_event(4,0,0,0,0)
