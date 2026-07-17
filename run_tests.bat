@echo off
chcp 65001 >nul
echo ========================================
echo Web UI Automation Test Framework
echo ========================================

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python not found, please install Python 3.8+
    pause
    exit /b 1
)

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing project dependencies...
pip install -r requirements.txt

REM Install Playwright browsers
echo Installing Playwright browsers...
set PLAYWRIGHT_DOWNLOAD_HOST=https://playwright-akamai.azureedge.net
playwright install

echo.
echo ========================================
echo Environment setup completed!
echo ========================================
echo.
echo Please select run mode:
echo 1. Run all tests (serial)
echo 2. Run all tests (parallel, 3 workers)
echo 3. Run smoke tests only
echo 4. Run regression tests only
echo 5. Run with specific browser (chromium)
echo 6. Generate Allure report
echo 7. Exit
echo.

set /p choice=Enter option (1-7):

if "%choice%"=="1" goto run_all
if "%choice%"=="2" goto run_all_parallel
if "%choice%"=="3" goto run_smoke
if "%choice%"=="4" goto run_regression
if "%choice%"=="5" goto run_chromium
if "%choice%"=="6" goto generate_report
if "%choice%"=="7" goto end

echo Invalid option!
goto end

:run_all
echo Running all tests (serial)...
python -m pytest
goto after_test

:run_all_parallel
echo Running all tests (parallel, 3 workers)...
python -m pytest -n 3
goto after_test

:run_smoke
echo Running smoke tests...
python -m pytest -m smoke
goto after_test

:run_regression
echo Running regression tests...
python -m pytest -m regression
goto after_test

:run_chromium
echo Running with Chromium browser...
python -m pytest --browser-type=chromium
goto after_test

:after_test
echo.
echo Test execution completed!
echo.
echo Generate Allure report? (y/n)
set /p generate=Enter:
if /i "%generate%"=="y" goto generate_report
goto end

:generate_report
echo Generating Allure report...
if not exist "reports\allure-results" (
    echo Error: Test results not found, please run tests first!
    goto end
)
allure generate reports/allure-results -o reports/allure-report --clean
echo.
echo Allure report generated!
echo Open report? (y/n)
set /p open_report=Enter:
if /i "%open_report%"=="y" (
    allure open reports/allure-report
)
goto end

:end
echo.
echo Thank you for using!
pause
