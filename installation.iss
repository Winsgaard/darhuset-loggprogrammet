; Installationsprogrammet, byggt med Inno Setup på GitHub: WipeCall-setup.exe.
;
; Installeras bara för det egna kontot, så varken installationen eller knappen Update behöver
; administratör. Genväg i Startmenyn, och programmet startar när man loggar in.
;
; Knappen Update kör samma fil tyst (/VERYSILENT). Programmet stängs, filerna byts och
; programmet startas igen av raden under [Run].
;
; Filen ska vara UTF-8 med BOM, annars läser Inno Setup å fel.

#ifndef Version
  #define Version "utveckling"
#endif

[Setup]
AppId={{ED3A8C28-F7C8-43BE-9E48-411DCED78910}
AppName=WipeCall
AppVersion={#Version}
AppPublisher=Dårhuset
VersionInfoVersion=1.0.0.0
DefaultDirName={localappdata}\Programs\WipeCall
PrivilegesRequired=lowest
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
OutputDir=dist
OutputBaseFilename=WipeCall-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=WipeCall
UninstallDisplayIcon={app}\WipeCall.exe
SetupIconFile=loggprogrammet\ogonen.ico
CloseApplications=force
RestartApplications=no

[InstallDelete]
; Filer som en äldre version hade men den nya inte har ska inte ligga kvar.
Type: filesandordirs; Name: "{app}\_internal"
; Programmet hette Loggprogrammet före 2026-12-14. Samma AppId gör WipeCall till en uppdatering av
; det, i samma mapp, och den gamla filen och genvägarna tas bort så att inte båda startar.
Type: files; Name: "{app}\Loggprogrammet.exe"
Type: files; Name: "{userprograms}\Dårhuset Loggprogrammet.lnk"
Type: files; Name: "{userstartup}\Dårhuset Loggprogrammet.lnk"

[Files]
Source: "dist\WipeCall\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\WipeCall"; Filename: "{app}\WipeCall.exe"
; Vid inloggningen startar programmet gömt, som ögonen vid klockan.
Name: "{userstartup}\WipeCall"; Filename: "{app}\WipeCall.exe"; Parameters: "--hidden"

[Run]
Filename: "{app}\WipeCall.exe"; Description: "Start WipeCall"; Flags: nowait postinstall
