@echo off
REM run_report.bat — activates venv and runs the report script
setlocal

cd /d "C:\cognifyz_python_internship\automate_csv_vscode_project"

REM Activate virtual environment (PowerShell activation won't work in cmd, so call the activate script)
call ".venv\Scripts\activate.bat"

REM Option A: Use environment variables (set these in System Environment or in a wrapper)
REM If you want to hard-code SMTP settings (NOT recommended), replace %SMTP_*% with literal values.
python automate_csv_report.py --input_dir "%CD%\data" --output_dir "%CD%\reports" --archive_dir "%CD%\archive" --make_pdf ^
  --email_to "%SMTP_EMAIL_TO%" --email_from "%SMTP_EMAIL_FROM%" --smtp_server "%SMTP_SERVER%" --smtp_port "%SMTP_PORT%" --smtp_user "%SMTP_USER%" --smtp_password "%SMTP_PASSWORD%"

REM Option B (uncomment and edit to hardcode — not recommended):
:: python automate_csv_report.py --input_dir "%CD%\data" --output_dir "%CD%\reports" --archive_dir "%CD%\archive" --make_pdf --email_to "you@example.com" --email_from "you@example.com" --smtp_server "smtp.gmail.com" --smtp_port 587 --smtp_user "you@example.com" --smtp_password "APP-PASSWORD"

endlocal
pause
