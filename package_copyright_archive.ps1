# PowerShell script to package the copyright proof files and calculate SHA-256 checksum

$basePath = "C:\Users\dhruv\.gemini\antigravity-ide\scratch\SmartAttendanceSystem"
$packageName = "Copyright_Proof_Package"
$packagePath = Join-Path $basePath $packageName
$zipPath = Join-Path $basePath "$packageName.zip"
$checksumPath = Join-Path $packagePath "6_Final_Submission\checksum_sha256.txt"

Write-Host "========================================="
Write-Host "      Copyright Packaging Utility        "
Write-Host "========================================="

# 1. Clean up old files
if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
    Write-Host "[*] Removed existing ZIP file"
}
if (Test-Path $checksumPath) {
    Remove-Item $checksumPath -Force
}

# 2. Compress the package folder to ZIP
Write-Host "[+] Compressing $packageName folder into ZIP archive..."
Compress-Archive -Path $packagePath -DestinationPath $zipPath -Force
Write-Host "[OK] Created ZIP archive: $zipPath"

# 3. Calculate SHA-256 Hash
Write-Host "[+] Generating SHA-256 integrity checksum..."
$hashObject = Get-FileHash -Path $zipPath -Algorithm SHA256
$hashString = $hashObject.Hash

# 4. Write checksum file inside Final Submission folder
$checksumContent = @"
================================================================================
SMART ATTENDANCE SYSTEM - COPYRIGHT ARCHIVE CHECKSUM
================================================================================
File: $packageName.zip
Algorithm: SHA-256
Checksum Hash: $hashString
Generated on: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
================================================================================
"@

Set-Content -Path $checksumPath -Value $checksumContent
Write-Host "[OK] SHA-256 Checksum generated: $hashString"
Write-Host "[OK] Saved checksum log to: $checksumPath"

# 5. Re-zip to include the checksum inside the final archive
Write-Host "[+] Re-compressing to include final checksum inside the ZIP..."
Remove-Item $zipPath -Force
Compress-Archive -Path $packagePath -DestinationPath $zipPath -Force
Write-Host "[OK] Final package ready: $zipPath"
Write-Host "========================================="
