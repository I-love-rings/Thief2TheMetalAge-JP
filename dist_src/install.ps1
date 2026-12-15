# 日本語化パッチの導入と取り外し（Windows PowerShell 5.1 と PowerShell 7 の両方で動く）
param([ValidateSet('install','uninstall')][string]$Mode='install',[string]$GameDir='')
$ErrorActionPreference='Stop'
$here=Split-Path -Parent $MyInvocation.MyCommand.Path
$info=Get-Content -LiteralPath (Join-Path $here 'info.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$latin=[Text.Encoding]::GetEncoding(28591)
function Read-Raw($p){ $latin.GetString([IO.File]::ReadAllBytes($p)) }
function Write-Raw($p,$s){ [IO.File]::WriteAllBytes($p,$latin.GetBytes($s)) }
function Test-Game($d){
    if(-not $d -or -not (Test-Path -LiteralPath $d -PathType Container)){ return $false }
    foreach($f in $info.need){ if(-not (Test-Path -LiteralPath (Join-Path $d $f))){ return $false } }
    foreach($f in $info.deny){ if(Test-Path -LiteralPath (Join-Path $d $f)){ return $false } }
    $true
}
function Find-Game{
    $c=@()
    if($GameDir){ $c+=$GameDir } else {
        $root=Split-Path -Parent $here; $c+=$root; $c+=(Split-Path -Parent $root)
        foreach($k in 'HKLM:\SOFTWARE\WOW6432Node\GOG.com\Games','HKLM:\SOFTWARE\GOG.com\Games'){
            if(Test-Path $k){ foreach($s in Get-ChildItem $k -ErrorAction SilentlyContinue){
                $p=[string]$s.GetValue('path'); if($p){ $c+=$p; foreach($n in $info.sub){ $c+=(Join-Path $p $n) } } } } }
    }
    foreach($d in $c){ if(Test-Game $d){ return (Resolve-Path -LiteralPath $d).ProviderPath } }
    if($GameDir){ return $null }
    Write-Host "ゲームのフォルダーが見つかりませんでした。"
    $d=(Read-Host "「$($info.title)」のフォルダーの場所を貼り付けて Enter を押してください").Trim().Trim('"')
    if(Test-Game $d){ return (Resolve-Path -LiteralPath $d).ProviderPath }
    $null
}
# ---- 設定ファイルの書き換え（取り外しでは、足した分だけを取り除く）
$B='; >>> jp-patch'; $E='; <<< jp-patch'
function Remove-Block($s){ [regex]::Replace($s,'(?s)(\r\n)?'+[regex]::Escape($B)+'.*?'+[regex]::Escape($E)+'\r\n','') }
function Edit-Ini($on){
    $p=Join-Path $game 'cam_mod.ini'; $s=Read-Raw $p
    $s=Remove-Block $s; $s=[regex]::Replace($s,'(?im)^([ \t]*mod_path[ \t]+)\.\\mods\\jp\+','$1')
    if($on){
        $m=[regex]::Matches($s,'(?im)^[ \t]*mod_path[ \t]+(?=[^\s;])')
        if($m.Count){ $x=$m[$m.Count-1]; $s=$s.Insert($x.Index+$x.Length,'.\mods\jp+') }
        else { $s+="`r`n$B`r`nmod_path .\mods\jp`r`n$E`r`n" }
    }
    Write-Raw $p $s
    $p=Join-Path $game 'cam_ext.cfg'; $s=Remove-Block (Read-Raw $p)
    if($on){ $s+="`r`n$B`r`n"+(($info.cfg -join "`r`n"))+"`r`n$E`r`n" }
    Write-Raw $p $s
    if($info.gamepad){
        $p=Join-Path $game 'gamepad.ini'; $had=Test-Path -LiteralPath $p; $s=''; if($had){ $s=Read-Raw $p }
        $s=Remove-Block $s
        if($on){
            $t="$B`r`nforce_language = japanese`r`nfallback_fonts = meiryo.ttc, YuGothR.ttc, msgothic.ttc`r`n$E`r`n"
            if($s -match '(?im)^[ \t]*force_language[ \t]*='){ Write-Host '（gamepad.ini に言語の指定があるため、そのままにしました）' }
            else{
                $m=[regex]::Match($s,'(?im)^\[locale\][^\n]*\n')
                if($m.Success){ $s=$s.Insert($m.Index+$m.Length,"`r`n$t") } else { $s+="`r`n"+$t.Replace("$B`r`n","$B`r`n[Locale]`r`n") }
            }
        }
        if($had -or $s){ Write-Raw $p $s }
        if(-not $had -and -not $s -and (Test-Path -LiteralPath $p)){ Remove-Item -LiteralPath $p }
    }
}
$cs=@'
using System; using System.IO; using System.Collections.Generic; using System.IO.Compression;
public static class JpMap {
  static uint[] T; static uint Crc(byte[] b){ if(T==null){ T=new uint[256]; for(uint i=0;i<256;i++){ uint c=i; for(int k=0;k<8;k++) c=(c&1)!=0?0xEDB88320u^(c>>1):c>>1; T[i]=c; } }
    uint r=0xFFFFFFFFu; foreach(byte x in b) r=T[(r^x)&255]^(r>>8); return ~r; }
  public class Item { public string Crf,Entry,Out; public uint Crc; public List<int> Pos=new List<int>(); public List<byte[]> Data=new List<byte[]>(); }
  public static List<Item> Load(string p){ var L=new List<Item>(); using(var r=new BinaryReader(new GZipStream(File.OpenRead(p),CompressionMode.Decompress))){
    if(new string(r.ReadChars(4))!="JPM1") throw new Exception("maps.dat"); int n=r.ReadInt32();
    while(n-->0){ var i=new Item(); i.Crf=r.ReadString(); i.Entry=r.ReadString(); i.Out=r.ReadString(); i.Crc=r.ReadUInt32(); int m=r.ReadInt32(); while(m-->0){ i.Pos.Add(r.ReadInt32()); i.Data.Add(r.ReadBytes(r.ReadUInt16())); } L.Add(i); } } return L; }
  public static byte[] Read(Stream s){ var m=new MemoryStream(); s.CopyTo(m); s.Dispose(); return m.ToArray(); }
  public static byte[] Apply(Item it,byte[] o){ if(Crc(o)!=it.Crc) return null;
    int w=BitConverter.ToUInt16(o,8)-BitConverter.ToUInt16(o,4)+1,h=BitConverter.ToUInt16(o,10)-BitConverter.ToUInt16(o,6)+1,bpl=BitConverter.ToUInt16(o,66);
    var px=new byte[bpl*h]; int p=128,q=0; while(q<px.Length){ byte b=o[p++]; int n=1; if(b>=0xC0){ n=b&63; b=o[p++]; } while(n-->0&&q<px.Length) px[q++]=b; }
    for(int k=0;k<it.Pos.Count;k++){ int a=it.Pos[k]; foreach(byte b in it.Data[k]){ px[a/w*bpl+a%w]=b; a++; } }
    var u=new MemoryStream(); u.Write(o,0,128); for(int y=0;y<h;y++){ int x=0; while(x<bpl){ byte b=px[y*bpl+x]; int n=1; while(n<63&&x+n<bpl&&px[y*bpl+x+n]==b) n++; if(n>1||b>=0xC0) u.WriteByte((byte)(0xC0|n)); u.WriteByte(b); x+=n; } }
    u.Write(o,o.Length-769,769); return u.ToArray(); }
}
'@
function Build-Maps($dst){
    $dat=Join-Path $here 'maps.dat'; if(-not (Test-Path -LiteralPath $dat)){ return }
    Write-Host '地図を日本語にしています……'
    Add-Type -TypeDefinition $cs
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zips=@{}; $ok=0; $ng=0
    try{
        foreach($i in [JpMap]::Load($dat)){
            $z=$zips[$i.Crf]
            if($null -eq $z){ $f=Join-Path $game $i.Crf; $z=$false; if(Test-Path -LiteralPath $f){ $z=[IO.Compression.ZipFile]::OpenRead($f) }; $zips[$i.Crf]=$z }
            $o=$null; if($z){ $en=$z.GetEntry($i.Entry); if($en){ $o=[JpMap]::Apply($i,[JpMap]::Read($en.Open())) } }
            if($null -eq $o){ $ng++; continue }
            $t=Join-Path $dst $i.Out; [void][IO.Directory]::CreateDirectory((Split-Path -Parent $t)); [IO.File]::WriteAllBytes($t,$o); $ok++
        }
    } finally { foreach($z in $zips.Values){ if($z){ $z.Dispose() } } }
    Write-Host "  $ok 枚"; if($ng){ Write-Host "  $ng 枚は、元の絵がこのパッチの想定と違うため英語のままです。" }
}
$mark='jp-patch'  # 自分の winmm.dll かどうかの見分け
function Test-OurDll($p){ (Test-Path -LiteralPath $p) -and ([Diagnostics.FileVersionInfo]::GetVersionInfo($p).InternalName -eq $mark) }
try{
    $game=Find-Game
    if(-not $game){ Write-Host "「$($info.title)」が見つからないため、何もしていません。"; exit 1 }
    Write-Host "ゲームのフォルダー: $game"
    $exe=Join-Path $game $info.exe
    foreach($p in Get-Process -Name ([IO.Path]::GetFileNameWithoutExtension($info.exe)) -ErrorAction SilentlyContinue){
        $path=$null; try{ $path=$p.Path }catch{}; if(-not $path -or $path -eq $exe){ Write-Host 'ゲームが起動しています。終了してから、もう一度実行してください。'; exit 1 } }
    $dll=Join-Path $game 'winmm.dll'; $jp=Join-Path $game 'mods\jp'; $loc=Join-Path $game 'mods\gamepad\locale\japanese.ini'
    $locMine=(Test-Path -LiteralPath $loc) -and (Select-String -LiteralPath $loc -SimpleMatch '日本語化パッチ用の日本語ロケール' -Encoding UTF8 -Quiet)
    if($Mode -eq 'install'){
        if((Test-Path -LiteralPath $dll) -and -not (Test-OurDll $dll)){ Write-Host 'ほかの MOD の winmm.dll があるため、中止しました。何も変更していません。'; exit 1 }
        if(Test-Path -LiteralPath $jp){ Remove-Item -LiteralPath $jp -Recurse -Force }
        [void][IO.Directory]::CreateDirectory($jp)
        Copy-Item -Path (Join-Path $here 'jp\*') -Destination $jp -Recurse -Force
        Build-Maps $jp
        Copy-Item -LiteralPath (Join-Path $here 'winmm.dll') -Destination $dll -Force
        if($info.gamepad -and (Test-Path -LiteralPath (Split-Path -Parent $loc)) -and ($locMine -or -not (Test-Path -LiteralPath $loc))){ Copy-Item -LiteralPath (Join-Path $here 'japanese.ini') -Destination $loc -Force }
        Edit-Ini $true
        Write-Host '日本語化パッチを入れました。'
    } else {
        Edit-Ini $false
        if(Test-OurDll $dll){ Remove-Item -LiteralPath $dll -Force }
        if(Test-Path -LiteralPath $jp){ Remove-Item -LiteralPath $jp -Recurse -Force }
        if($locMine){ Remove-Item -LiteralPath $loc -Force }
        $m=Join-Path $game 'mods'; if((Test-Path -LiteralPath $m) -and -not (Get-ChildItem -LiteralPath $m -Force)){ Remove-Item -LiteralPath $m }
        Write-Host '日本語化パッチを取り外しました。'
    }
    exit 0
} catch {
    Write-Host "うまくいきませんでした: $($_.Exception.Message)"
    Write-Host 'ゲームが起動していないか、ゲームのフォルダーに書き込めるかを確かめてください。'
    exit 1
}
