# Deploy to GitHub Script
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   India E-Waste Map - GitHub Deployer    " -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check/Set Git Identity
$email = git config user.email
if (-not $email) {
    Write-Host "Git user.email is not set." -ForegroundColor Yellow
    $email = Read-Host "Enter your email address (for git commit)"
    git config user.email "$email"
    $name = Read-Host "Enter your name (for git commit)"
    git config user.name "$name"
} else {
    Write-Host "Git identity found: $email" -ForegroundColor Green
}

# 2. Add files and commit
Write-Host "`nStaging files..." -ForegroundColor Cyan
git add .
$status = git status --porcelain
if ($status) {
    Write-Host "Committing changes..." -ForegroundColor Cyan
    git commit -m "Initial release of India E-Waste Map"
} else {
    Write-Host "Nothing to commit." -ForegroundColor Green
}

# 3. Configure Remote
$remote = git remote get-url origin 2>$null
if (-not $remote) {
    Write-Host "`nNo remote repository configured." -ForegroundColor Yellow
    Write-Host "Please create a repository at: https://github.com/new" -ForegroundColor White
    Write-Host "Name it 'IndiaEwasteDisposal' (or similar)." -ForegroundColor White
    $repoUrl = Read-Host "Enter the full URL of your new GitHub repository (e.g., https://github.com/YourUser/Repo.git)"
    if ($repoUrl) {
        git remote add origin $repoUrl
        git branch -M main
    }
} else {
    Write-Host "`nRemote origin already set to: $remote" -ForegroundColor Green
}

# 4. Push
Write-Host "`nPushing to GitHub..." -ForegroundColor Cyan
Write-Host "A browser window or login prompt may appear..." -ForegroundColor Yellow
git push -u origin main

if ($?) {
    Write-Host "`nSUCCESS! Deployed to GitHub." -ForegroundColor Green
    Write-Host "Don't forget to update the link in your presentation!" -ForegroundColor Yellow
    Pause
} else {
    Write-Host "`nPush failed. Please check your URL and credentials." -ForegroundColor Red
    Pause
}
