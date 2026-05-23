' Silent launcher for CV Updater - avoids flashing a console window.
' Author: MD Naimur Rashid
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = scriptDir
sh.Run """" & scriptDir & "\CV Updater.bat""", 0, False
