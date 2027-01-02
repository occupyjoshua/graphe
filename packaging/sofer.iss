; Sofer Windows Installer (Inno Setup 6)
; User-level install (no admin required) to %LOCALAPPDATA%\Sofer.
; Personal notes, highlights, and bookmarks live in %APPDATA%\Sofer\notes.db
; and are preserved automatically across upgrades and uninstalls.

#ifndef AppVersion
  #define AppVersion "0.2.1"
#endif
#ifndef StageDir
  #define StageDir "..\dist\win-stage"
#endif
#ifndef OutputDir
  #define OutputDir "..\dist"
#endif
#ifndef OutputBase
  #define OutputBase "sofer-v0.2.1-windows-x86_64-setup"
#endif

[Setup]
AppId={{4C9A17E2-7D31-4B8F-9E42-6B2F1D08A514}
AppName=Sofer
AppVersion={#AppVersion}
AppVerName=Sofer {#AppVersion}
AppPublisher=occupyjoshua
AppPublisherURL=https://github.com/occupyjoshua/sofer
AppSupportURL=https://github.com/occupyjoshua/sofer/issues
AppUpdatesURL=https://github.com/occupyjoshua/sofer/releases
DefaultDirName={localappdata}\Sofer
DefaultGroupName=Sofer
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir={#OutputDir}
OutputBaseFilename={#OutputBase}
SetupIconFile=..\assets\icons\sofer.ico
UninstallDisplayIcon={app}\sofer.ico
UninstallDisplayName=Sofer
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
Name: "{autoprograms}\Sofer"; Filename: "{app}\sofer.exe"; IconFilename: "{app}\sofer.ico"; Comment: "Offline Bible study application"
Name: "{autodesktop}\Sofer"; Filename: "{app}\sofer.exe"; IconFilename: "{app}\sofer.ico"; Comment: "Offline Bible study application"; Tasks: desktopicon

[Run]
Filename: "{app}\sofer.exe"; Description: "Launch Sofer"; Flags: nowait postinstall skipifsilent
