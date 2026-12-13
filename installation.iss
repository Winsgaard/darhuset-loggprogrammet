; Installationsprogrammet, byggt med Inno Setup på GitHub: Loggprogrammet-setup.exe.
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
AppName=Dårhuset Loggprogrammet
AppVersion={#Version}
AppPublisher=Dårhuset
VersionInfoVersion=1.0.0.0
DefaultDirName={localappdata}\Programs\Darhuset Loggprogrammet
PrivilegesRequired=lowest
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
OutputDir=dist
OutputBaseFilename=Loggprogrammet-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=Dårhuset Loggprogrammet
UninstallDisplayIcon={app}\Loggprogrammet.exe
CloseApplications=force
RestartApplications=no

[InstallDelete]
; Filer som en äldre version hade men den nya inte har ska inte ligga kvar.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\Loggprogrammet\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\Dårhuset Loggprogrammet"; Filename: "{app}\Loggprogrammet.exe"
Name: "{userstartup}\Dårhuset Loggprogrammet"; Filename: "{app}\Loggprogrammet.exe"

[Run]
Filename: "{app}\Loggprogrammet.exe"; Description: "Start Loggprogrammet"; Flags: nowait postinstall
