@echo off
echo.
echo Processing Pull Request %PULL_REQUEST_NUMBER%
echo.
cd \\

cd %GITHUB_REPO_PATH%
git checkout %BASE_BRANCH%
git pull

git checkout %TARGET_BRANCH%
git pull
git merge %BASE_BRANCH%
