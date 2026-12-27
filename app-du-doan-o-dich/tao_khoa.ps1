# Tạo chứng chỉ trong kho của người dùng Windows đang chạy, rồi dùng nó mã hóa một khóa cột mới.
# In ra hai dòng: đường dẫn chứng chỉ, giá trị khóa cột đã mã hóa (hex). Cần Windows PowerShell 5.1 (có sẵn trong Windows).
param([string]$Ten = "DuDoanODich")
$ErrorActionPreference = "Stop"
$cc = New-SelfSignedCertificate -Subject "CN=$Ten Always Encrypted" -CertStoreLocation Cert:\CurrentUser\My `
  -KeyExportPolicy Exportable -Type DocumentEncryptionCert -KeyUsage DataEncipherment -KeySpec KeyExchange `
  -KeyLength 2048 -NotAfter (Get-Date).AddYears(10)
$khoa = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($khoa)
$duongDan = "CurrentUser/My/" + $cc.Thumbprint
Add-Type -AssemblyName System.Data
$kho = New-Object System.Data.SqlClient.SqlColumnEncryptionCertificateStoreProvider
$maHoa = $kho.EncryptColumnEncryptionKey($duongDan, "RSA_OAEP", $khoa)
Write-Output $duongDan
Write-Output ([System.BitConverter]::ToString($maHoa) -replace "-", "")
