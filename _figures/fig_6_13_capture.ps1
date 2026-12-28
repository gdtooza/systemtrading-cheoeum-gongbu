# [그림 6-13] 왼쪽 — get_holdings.py 실행 터미널 캡처
# 실행: powershell -NoProfile -ExecutionPolicy Bypass -File _figures\fig_6_13_capture.ps1
# 새 콘솔 창에서 Get-Date와 get_holdings.py를 실행하고, 그 창만 잘라 _figures\out\fig_6_13_terminal.png로 저장한다.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$trading = Join-Path $root "trading"
$out = Join-Path $PSScriptRoot "out\fig_6_13_terminal.png"
New-Item -ItemType Directory -Force (Split-Path $out) | Out-Null
$title = "fig_6_13_get_holdings"
$fontSize, $cols = 26, 104                 # 인쇄용으로 글자를 키우고, 가장 긴 줄이 안 잘리는 너비

$inner = @"
`$Host.UI.RawUI.WindowTitle = '$title'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
`$env:PYTHONIOENCODING = 'utf-8'
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class ConFont {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct INFO { public int cbSize; public int nFont; public short X; public short Y; public int Family; public int Weight;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string Face; }
  [DllImport("kernel32.dll")] static extern IntPtr GetStdHandle(int h);
  [DllImport("kernel32.dll")] static extern bool GetCurrentConsoleFontEx(IntPtr h, bool max, ref INFO i);
  [DllImport("kernel32.dll")] static extern bool SetCurrentConsoleFontEx(IntPtr h, bool max, ref INFO i);
  public static void Size(short y) { var h = GetStdHandle(-11); var i = new INFO(); i.cbSize = Marshal.SizeOf(i);
    GetCurrentConsoleFontEx(h, false, ref i); i.X = 0; i.Y = y; SetCurrentConsoleFontEx(h, false, ref i); }
}
'@
[ConFont]::Size($fontSize)
`$Host.UI.RawUI.BufferSize = New-Object Management.Automation.Host.Size($cols, 300)
`$Host.UI.RawUI.WindowSize = New-Object Management.Automation.Host.Size($cols, 9)
Set-Location '$trading'
Clear-Host
Write-Host "PS `$PWD> Get-Date -Format 'yyyy-MM-dd HH:mm:ss'"
Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
Write-Host "PS `$PWD> python get_holdings.py"
python get_holdings.py
"@
$enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($inner))
$proc = Start-Process conhost.exe -ArgumentList "powershell.exe -NoProfile -NoExit -EncodedCommand $enc" -PassThru

Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern bool SetWindowText(IntPtr h, string t);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out RECT r, int s);
  public struct RECT { public int Left, Top, Right, Bottom; }
}
"@
[Win]::SetProcessDPIAware() | Out-Null

$h = [IntPtr]::Zero
for ($i = 0; $i -lt 80 -and $h -eq [IntPtr]::Zero; $i++) {
    Start-Sleep -Milliseconds 250
    $p = Get-Process | Where-Object { $_.MainWindowTitle -eq $title } | Select-Object -First 1
    if ($p) { $h = $p.MainWindowHandle }
}
if ($h -eq [IntPtr]::Zero) { throw "콘솔 창을 못 찾았다." }
Start-Sleep -Seconds 8                     # 토큰·잔고 조회가 끝날 때까지
[Win]::SetWindowText($h, "Windows PowerShell") | Out-Null
[Win]::ShowWindow($h, 9) | Out-Null
Start-Sleep -Milliseconds 600

# 다른 창에 가려져 있어도 이 창 내용만 받도록 화면 복사 대신 PrintWindow를 쓴다.
$full, $r = (New-Object Win+RECT), (New-Object Win+RECT)
[Win]::GetWindowRect($h, [ref]$full) | Out-Null
[Win]::DwmGetWindowAttribute($h, 9, [ref]$r, [Runtime.InteropServices.Marshal]::SizeOf($r)) | Out-Null   # 그림자 뺀 창 테두리
$all = New-Object Drawing.Bitmap ($full.Right - $full.Left), ($full.Bottom - $full.Top)
$g = [Drawing.Graphics]::FromImage($all)
$hdc = $g.GetHdc()
[Win]::PrintWindow($h, $hdc, 2) | Out-Null                # 2 = PW_RENDERFULLCONTENT
$g.ReleaseHdc($hdc); $g.Dispose()
$w, $hgt = ($r.Right - $r.Left), ($r.Bottom - $r.Top)
$bmp = $all.Clone((New-Object Drawing.Rectangle ($r.Left - $full.Left), ($r.Top - $full.Top), $w, $hgt), $all.PixelFormat)
$bmp.Save($out, [Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose(); $all.Dispose()
Write-Host "저장: $out ($w x $hgt)"
Write-Host "콘솔 창은 그대로 열어 둔다. 확인 후 닫으면 된다."
