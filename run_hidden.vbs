Set objShell = CreateObject("WScript.Shell")
scriptDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
pythonw = "C:\Users\userg\AppData\Local\Programs\Python\Python310\pythonw.exe"
cmd = """" & pythonw & """ """ & scriptDir & "\src\main.py"""
objShell.CurrentDirectory = scriptDir
objShell.Run cmd, 0, False
