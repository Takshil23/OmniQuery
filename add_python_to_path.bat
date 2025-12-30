@echo off
echo Adding Python 3.10 to PATH...
set PATH=%PATH%;C:\Users\paras\AppData\Local\Programs\Python\Python310;C:\Users\paras\AppData\Local\Programs\Python\Python310\Scripts

REM Create a symbolic link for python command
if not exist "%USERPROFILE%\python.cmd" (
  echo @echo off > "%USERPROFILE%\python.cmd"
  echo C:\Users\paras\AppData\Local\Programs\Python\Python310\python.exe %%* >> "%USERPROFILE%\python.cmd"
  echo Created symbolic link for python command at %USERPROFILE%\python.cmd
  echo Add %USERPROFILE% to your PATH to use 'python' command
)

echo Python has been added to PATH for this session.
echo.
C:\Users\paras\AppData\Local\Programs\Python\Python310\python.exe --version
echo.
echo If you want to add Python permanently to your PATH, open Windows Settings:
echo 1. Search for "Environment Variables" in Windows Search
echo 2. Click "Edit the system environment variables"
echo 3. Click "Environment Variables..."
echo 4. Under "User variables", select "Path" and click "Edit"
echo 5. Click "New" and add "C:\Users\paras\AppData\Local\Programs\Python\Python310"
echo 6. Click "New" again and add "C:\Users\paras\AppData\Local\Programs\Python\Python310\Scripts"
echo 7. Click "New" again and add "%USERPROFILE%" (if you created the python.cmd)
echo 8. Click "OK" on all dialogs
echo.
echo For now, use "C:\Users\paras\AppData\Local\Programs\Python\Python310\python.exe" directly
echo or run this batch file in each new terminal session.
pause 