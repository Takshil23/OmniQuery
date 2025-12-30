# This script permanently adds Python 3.10 to your PATH environment variable

# Get current user PATH
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

# Check if paths already exist in the PATH to avoid duplicates
$pythonPath = "C:\Users\paras\AppData\Local\Programs\Python\Python310"
$scriptsPath = "C:\Users\paras\AppData\Local\Programs\Python\Python310\Scripts"
$userPath = "C:\Users\paras"

$pathsToAdd = @()

if ($currentPath -notlike "*$pythonPath*") { 
    $pathsToAdd += $pythonPath 
}

if ($currentPath -notlike "*$scriptsPath*") { 
    $pathsToAdd += $scriptsPath 
}

if ($currentPath -notlike "*$userPath*") { 
    $pathsToAdd += $userPath 
}

# Only update PATH if there are new paths to add
if ($pathsToAdd.Count -gt 0) {
    $newPath = $currentPath
    if ($currentPath.EndsWith(';')) {
        $newPath += [string]::Join(';', $pathsToAdd)
    } else {
        $newPath += ';' + [string]::Join(';', $pathsToAdd)
    }
    
    # Update the user PATH
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    
    Write-Host "Python paths have been permanently added to your PATH environment variable." -ForegroundColor Green
    Write-Host "Added: $([string]::Join(', ', $pathsToAdd))" -ForegroundColor Yellow
} else {
    Write-Host "All Python paths are already in your PATH environment variable." -ForegroundColor Cyan
}

# Verify the Python installation
Write-Host "`nVerifying Python installation. You should see version 3.10.11 below:" -ForegroundColor Green
Write-Host "Note: You may need to restart your terminal or computer for changes to take effect." -ForegroundColor Yellow
& "C:\Users\paras\AppData\Local\Programs\Python\Python310\python.exe" --version 