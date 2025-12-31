@echo off
REM Script to push repository to GitHub
REM Make sure you've created the repository on GitHub first!

echo ============================================================
echo Pushing Camoufox Testing Repository to GitHub
echo ============================================================
echo.

REM Replace YOUR_USERNAME with your actual GitHub username
set GITHUB_USERNAME=YOUR_USERNAME
set REPO_NAME=camoufox-testing

echo Step 1: Adding remote repository...
git remote add origin https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git

echo.
echo Step 2: Renaming branch to main...
git branch -M main

echo.
echo Step 3: Pushing to GitHub...
git push -u origin main

echo.
echo ============================================================
echo Done! Check your repository at:
echo https://github.com/%GITHUB_USERNAME%/%REPO_NAME%
echo ============================================================
pause

