; Graphe Windows Installer (Inno Setup 6)
; User-level install (no admin required) to %LOCALAPPDATA%\Graphe.
; Personal notes, highlights, and bookmarks live in %APPDATA%\Graphe\notes.db
; and are preserved automatically across upgrades and uninstalls.

#ifndef AppVersion
  #define AppVersion "0.2.0"
#endif
#ifndef StageDir
  #define StageDir "..\dist\win-stage"
#endif
#ifndef OutputDir
  #define OutputDir "..\dist"
#endif
#ifndef OutputBase
  #define OutputBase "graphe-v0.2.0-windows-x86_64-setup"
#endif

[Setup]
AppId={{8F6E2C49-4B27-4E91-9A3D-1C5E8A72D301}
AppName=Graphe
AppVersion={#AppVersion}
AppVerName=Graphe {#AppVersion}
AppPublisher=occupyjoshua
AppPublisherURL=https://github.com/occupyjoshua/graphe
AppSupportURL=https://github.com/occupyjoshua/graphe/issues
AppUpdatesURL=https://github.com/occupyjoshua/graphe/releases
DefaultDirName={localappdata}\Graphe
DefaultGroupName=Graphe
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir={#OutputDir}
OutputBaseFilename={#OutputBase}
SetupIconFile=..\assets\icons\graphe.ico
UninstallDisplayIcon={app}\graphe.ico
UninstallDisplayName=Graphe
LicenseFile=..\LICENSE
Compression=lzma2/normal
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "{#StageDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Graphe"; Filename: "{app}\graphe.exe"; IconFilename: "{app}\graphe.ico"; Comment: "Offline Bible study application"
Name: "{autodesktop}\Graphe"; Filename: "{app}\graphe.exe"; IconFilename: "{app}\graphe.ico"; Comment: "Offline Bible study application"; Tasks: desktopicon

[Run]
Filename: "{app}\graphe.exe"; Description: "Launch Graphe"; Flags: nowait postinstall skipifsilent
