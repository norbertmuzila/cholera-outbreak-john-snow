@echo off
REM Generate PDF Report Helper Script
echo Generating PDF Report...
python generate_report.py
if exist "Cholera_Analysis_Report.pdf" (
    echo.
    echo ✓ Report generated successfully!
    echo Opening PDF...
    start Cholera_Analysis_Report.pdf
) else (
    echo.
    echo Error: PDF was not generated. Check Python output above.
    pause
)
