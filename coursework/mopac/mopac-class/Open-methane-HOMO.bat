@echo off
cd /d "%~dp0"
set "JAVA_BIN=C:\Program Files\Eclipse Adoptium\jre-21.0.12.101-hotspot\bin\java.exe"
if not exist "%JAVA_BIN%" set "JAVA_BIN=java"
start "" "%JAVA_BIN%" -Xmx512m -jar "%~dp0Jmol.jar" -s "%~dp0open_methane_homo.spt"
