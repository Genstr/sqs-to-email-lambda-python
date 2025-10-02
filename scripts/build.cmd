@echo off
SETLOCAL ENABLEDELAYEDEXPANSION
set PROJECT_ROOT=%~dp0..\
set DIST_DIR=%PROJECT_ROOT%dist
set BUILD_DIR=%DIST_DIR%\build
set ZIP_FILE=%DIST_DIR%\sqs_to_email_lambda.zip
if exist %DIST_DIR% rmdir /S /Q %DIST_DIR%
mkdir %BUILD_DIR%
robocopy %PROJECT_ROOT%sqs_to_email_lambda %BUILD_DIR%\sqs_to_email_lambda /E >NUL
python -m pip install -r %PROJECT_ROOT%requirements-runtime.txt -t %BUILD_DIR% --no-cache-dir >NUL
for /d /r %BUILD_DIR% %%d in (__pycache__) do rmdir /S /Q "%%d"
powershell -Command "Compress-Archive -Path '%BUILD_DIR%\*' -DestinationPath '%ZIP_FILE%'"
echo Created artifact: %ZIP_FILE%
ENDLOCAL