!include "FileFunc.nsh"
!include "MUI2.nsh"

!define APPNAME "IMVY"
!define IMVU_VERSION $%IMVU_VERSION%
!define IMVY_VERSION $%IMVY_VERSION%
!define APP_VERSION $%APP_VERSION%
!define APP_EXE "IMVUClient.exe"
!define IMVY_PATCHER $%IMVY_PATCHER%
!define OUTFILE_NAME $%OUTFILE_NAME%

!ifndef OUTDIR
!define OUTDIR ..
!endif

!define APP_UNINSTALL "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"

; General

  Name "${APPNAME}"
  BrandingText "IMVY ${APP_VERSION}"

  OutFile "${OUTDIR}\${OUTFILE_NAME}"
  Unicode true

  InstallDir "$LOCALAPPDATA\IMVY"
  InstallDirRegKey HKCU "Software\${APPNAME}" ""

  RequestExecutionLevel user

  ShowInstDetails show

; Compiler Flags

  SetCompressor lzma
  SetDateSave off

; Variables

  Var SMDIR
  Var PRE_FILE
  Var MAN_FILE
  Var IS_PRE

; Interface Settings
  !define MUI_ICON "imvy.ico"
  !define MUI_UNICON "imvy.ico"

  !define MUI_ABORTWARNING
  !define MUI_FINISHPAGE_NOAUTOCLOSE
  !define MUI_UNFINISHPAGE_NOAUTOCLOSE

  !define MUI_FINISHPAGE_SHOWREADME ""
  !define MUI_FINISHPAGE_SHOWREADME_TEXT "Create Desktop Shortcut"
  !define MUI_FINISHPAGE_SHOWREADME_FUNCTION CreateDesktopShortcut

  !define MUI_FINISHPAGE_RUN "$INSTDIR\${APP_EXE}"

; Pages

  !insertmacro MUI_PAGE_WELCOME
  !insertmacro MUI_PAGE_DIRECTORY

  ;Start Menu Folder Page Configuration
  !define MUI_STARTMENUPAGE_REGISTRY_ROOT "HKCU" 
  !define MUI_STARTMENUPAGE_REGISTRY_KEY "Software\${APPNAME}" 
  !define MUI_STARTMENUPAGE_REGISTRY_VALUENAME "Start Menu Folder"
  !define MUI_STARTMENUPAGE_DEFAULTFOLDER "${APPNAME}"

  !insertmacro MUI_PAGE_STARTMENU Application $SMDIR

  !insertmacro MUI_PAGE_INSTFILES
  !insertmacro MUI_PAGE_FINISH

  !insertmacro MUI_UNPAGE_WELCOME
  !insertmacro MUI_UNPAGE_CONFIRM
  !insertmacro MUI_UNPAGE_INSTFILES
  !insertmacro MUI_UNPAGE_FINISH

;Languages
 
  !insertmacro MUI_LANGUAGE "English"

; Versioning

  VIProductVersion "${IMVU_VERSION}.0.0"
  VIFileVersion "${IMVU_VERSION}.0.0"
  VIAddVersionKey /LANG=${LANG_ENGLISH} "FileVersion" "${APP_VERSION}"
  VIAddVersionKey /LANG=${LANG_ENGLISH} "LegalCopyright" "${APPNAME}"
  VIAddVersionKey /LANG=${LANG_ENGLISH} "ProductName" "${APPNAME}"
  VIAddVersionKey /LANG=${LANG_ENGLISH} "ProductVersion" "${APP_VERSION}"
  VIAddVersionKey /LANG=${LANG_ENGLISH} "FileDescription" "Application Installer"

; Sections

Section "${APPNAME}" SecInstall
  SectionIn RO

  InitPluginsDir

  File /oname=$PLUGINSDIR\IMVY-Patcher.exe "${IMVY_PATCHER}"

  CreateDirectory "$INSTDIR"

  ; Record the files and folders that already exist in $INSTDIR.
  FileOpen $PRE_FILE "$PLUGINSDIR\pre.txt" w
  StrCpy $R0 ""
  Call EnumPre
  FileClose $PRE_FILE

  ; Verify the user's IMVU 554.10, copy it and apply IMVY patches to the copy.
  StrCpy $0 0
  ExecWait '"$PLUGINSDIR\IMVY-Patcher.exe" --target "$INSTDIR"' $0
  IntCmp $0 0 patcher_ok
    IfSilent +2
      MessageBox MB_ICONSTOP|MB_OK "IMVY setup failed. Check $TEMP\IMVY-Patcher.log. Your existing IMVU install was not changed."
    SetErrorLevel 1
    Abort
  patcher_ok:

  SetOutPath "$INSTDIR"

  WriteUninstaller "$INSTDIR\${APPNAME} Uninstall.exe"

  ; Record only the files and folders that this install added.
  FileOpen $MAN_FILE "$PLUGINSDIR\manifest.txt" w
  StrCpy $R0 ""
  Call EnumPost
  FileClose $MAN_FILE

  Delete "$INSTDIR\${APPNAME} Uninstall.dat"
  CopyFiles /SILENT "$PLUGINSDIR\manifest.txt" "$INSTDIR"
  Rename "$INSTDIR\manifest.txt" "$INSTDIR\${APPNAME} Uninstall.dat"

  ${GetSize} "$INSTDIR" "" $0 $1 $2

  WriteRegStr HKCU "Software\${APPNAME}" "" $INSTDIR

  WriteRegStr HKCU "${APP_UNINSTALL}" "DisplayName" "${APPNAME}"
  WriteRegStr HKCU "${APP_UNINSTALL}" "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKCU "${APP_UNINSTALL}" "DisplayIcon" "$INSTDIR\${APPNAME} Uninstall.exe"
  WriteRegStr HKCU "${APP_UNINSTALL}" "UninstallString" "$INSTDIR\${APPNAME} Uninstall.exe"
  WriteRegStr HKCU "${APP_UNINSTALL}" "InstallLocation" "$INSTDIR"
  WriteRegDWORD HKCU "${APP_UNINSTALL}" "EstimatedSize" "$0"

  !insertmacro MUI_STARTMENU_WRITE_BEGIN Application

    CreateDirectory "$SMPROGRAMS\$SMDIR"
    CreateShortCut "$SMPROGRAMS\$SMDIR\${APPNAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APPNAME} Uninstall.exe"
    CreateShortCut "$SMPROGRAMS\$SMDIR\Uninstall ${APPNAME}.lnk" "$INSTDIR\${APPNAME} Uninstall.exe" "" "$INSTDIR\${APPNAME} Uninstall.exe"
  
  !insertmacro MUI_STARTMENU_WRITE_END
SectionEnd

Section "Uninstall"
  ; Delete only the files listed in the install manifest.
  IfFileExists "$INSTDIR\${APPNAME} Uninstall.dat" 0 no_manifest
    FileOpen $0 "$INSTDIR\${APPNAME} Uninstall.dat" r
    un_file_loop:
      FileRead $0 $1
      StrCmp $1 "" un_file_done
      StrCpy $4 $1 1 -1
      StrCmp $4 "$\n" 0 +2
        StrCpy $1 $1 -1
      StrCpy $4 $1 1 -1
      StrCmp $4 "$\r" 0 +2
        StrCpy $1 $1 -1
      StrCpy $2 $1 1
      StrCmp $2 "F" 0 un_file_next
        StrCpy $3 $1 "" 2
        Delete /REBOOTOK "$INSTDIR\$3"
      un_file_next:
      Goto un_file_loop
    un_file_done:
    FileClose $0

    ; Delete only the folders that the install created. This also removes
    ; files that the client creates inside its own folders at runtime.
    FileOpen $0 "$INSTDIR\${APPNAME} Uninstall.dat" r
    un_dir_loop:
      FileRead $0 $1
      StrCmp $1 "" un_dir_done
      StrCpy $4 $1 1 -1
      StrCmp $4 "$\n" 0 +2
        StrCpy $1 $1 -1
      StrCpy $4 $1 1 -1
      StrCmp $4 "$\r" 0 +2
        StrCpy $1 $1 -1
      StrCpy $2 $1 1
      StrCmp $2 "D" 0 un_dir_next
        StrCpy $3 $1 "" 2
        RMDir /r /REBOOTOK "$INSTDIR\$3"
      un_dir_next:
      Goto un_dir_loop
    un_dir_done:
    FileClose $0
    Delete "$INSTDIR\${APPNAME} Uninstall.dat"
  no_manifest:

  ; Runtime log files created at the root of the install folder.
  Delete /REBOOTOK "$INSTDIR\IMVUClient.exe.log"
  Delete /REBOOTOK "$INSTDIR\IMVUQualityAgent.log"
  Delete /REBOOTOK "$INSTDIR\IMVUupdater.exe.log"

  !insertmacro MUI_STARTMENU_GETFOLDER Application $SMDIR

  Delete "$SMPROGRAMS\$SMDIR\${APPNAME}.lnk"
  Delete "$SMPROGRAMS\$SMDIR\Uninstall ${APPNAME}.lnk"
  Delete "$DESKTOP\${APPNAME}.lnk"
  
  RMDIR "$SMPROGRAMS\$SMDIR"

  Delete "$INSTDIR\${APPNAME} Uninstall.exe"
  RMDir /REBOOTOK "$INSTDIR"

  DeleteRegKey HKCU "Software\${APPNAME}"
  DeleteRegKey HKCU "${APP_UNINSTALL}"
SectionEnd

Function CreateDesktopShortcut
  CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APPNAME} Uninstall.exe"
FunctionEnd

; Write every pre-existing file and folder to the pre-install list.
Function EnumPre
  Push $R1
  Push $R2
  Push $R3
  Push $R4
  Push $R5
  Push $R6
  Push $R7

  StrCpy $R1 "$INSTDIR"
  StrCmp $R0 "" +2
    StrCpy $R1 "$INSTDIR\$R0"

  FindFirst $R3 $R4 "$R1\*"
  enum_pre_loop:
    StrCmp $R4 "" enum_pre_done
    StrCmp $R4 "." enum_pre_next
    StrCmp $R4 ".." enum_pre_next

    StrCpy $R5 "$R1\$R4"
    StrCpy $R6 "$R4"
    StrCmp $R0 "" +2
      StrCpy $R6 "$R0\$R4"

    System::Call 'kernel32::GetFileAttributes(t "$R5") i .r7'
    IntCmp $7 -1 enum_pre_isfile
    IntOp $7 $7 & 0x10
    IntCmp $7 0 enum_pre_isfile enum_pre_isdir enum_pre_isdir

  enum_pre_isdir:
    FileWrite $PRE_FILE "D|$R6$\r$\n"
    Push $R0
    StrCpy $R0 "$R6"
    Call EnumPre
    Pop $R0
    Goto enum_pre_next

  enum_pre_isfile:
    FileWrite $PRE_FILE "F|$R6$\r$\n"

  enum_pre_next:
    FindNext $R3 $R4
    Goto enum_pre_loop

  enum_pre_done:
    FindClose $R3

  Pop $R7
  Pop $R6
  Pop $R5
  Pop $R4
  Pop $R3
  Pop $R2
  Pop $R1
FunctionEnd

; Return 1 in $IS_PRE if the entry is in the pre-install list.
Function IsPreExisting
  Push $R1
  Push $R2
  Push $R3
  Push $R4
  Push $R5
  Push $R6
  Push $R7

  StrCpy $IS_PRE 0
  FileOpen $R7 "$PRE_FILE" r
  is_pre_loop:
    FileRead $R7 $R6
    StrCmp $R6 "" is_pre_done
    StrCpy $R5 $R6 1 -1
    StrCmp $R5 "$\n" 0 +2
      StrCpy $R6 $R6 -1
    StrCpy $R5 $R6 1 -1
    StrCmp $R5 "$\r" 0 +2
      StrCpy $R6 $R6 -1
    StrCmp $R6 $R1 is_pre_match
    Goto is_pre_loop
  is_pre_match:
    StrCpy $IS_PRE 1
  is_pre_done:
    FileClose $R7

  Pop $R7
  Pop $R6
  Pop $R5
  Pop $R4
  Pop $R3
  Pop $R2
  Pop $R1
FunctionEnd

; Write entries that are new since the pre-install list to the manifest.
Function EnumPost
  Push $R0
  Push $R1
  Push $R2
  Push $R3
  Push $R4
  Push $R5
  Push $R6
  Push $R7
  Push $R8
  Push $R9

  StrCpy $R1 "$INSTDIR"
  StrCmp $R0 "" +2
    StrCpy $R1 "$INSTDIR\$R0"

  FindFirst $R2 $R3 "$R1\*"
  enum_post_loop:
    StrCmp $R3 "" enum_post_done
    StrCmp $R3 "." enum_post_next
    StrCmp $R3 ".." enum_post_next

    StrCpy $R4 "$R1\$R3"
    StrCpy $R5 "$R3"
    StrCmp $R0 "" +2
      StrCpy $R5 "$R0\$R3"

    System::Call 'kernel32::GetFileAttributes(t "$R4") i .r7'
    IntCmp $7 -1 enum_post_isfile
    IntOp $7 $7 & 0x10
    IntCmp $7 0 enum_post_isfile enum_post_isdir enum_post_isdir

  enum_post_isdir:
    StrCpy $R8 "D|$R5"
    Call IsPreExisting
    StrCmp $IS_PRE 1 enum_post_dir_recurse
    FileWrite $MAN_FILE "$R8$\r$\n"
  enum_post_dir_recurse:
    Push $R0
    StrCpy $R0 "$R5"
    Call EnumPost
    Pop $R0
    Goto enum_post_next

  enum_post_isfile:
    StrCpy $R8 "F|$R5"
    Call IsPreExisting
    StrCmp $IS_PRE 1 enum_post_next
    FileWrite $MAN_FILE "$R8$\r$\n"

  enum_post_next:
    FindNext $R2 $R3
    Goto enum_post_loop

  enum_post_done:
    FindClose $R2

  Pop $R9
  Pop $R8
  Pop $R7
  Pop $R6
  Pop $R5
  Pop $R4
  Pop $R3
  Pop $R2
  Pop $R1
  Pop $R0
FunctionEnd
