#!/usr/bin/pwsh

Import-Module /opt/psweb/lib.ps1

Set-RequestVariables

$sess = Get-Session

if ($null -eq $sess) {
    Write-Response -status "401 Unauthorized" -body (Read-Template "unauthorized")
    Exit
}

$username = $sess.username

if ($username -eq "admin") {
    Write-Response -body (Get-Content /opt/psweb/flag.txt)
} else {
    Write-Response -status "401 Unauthorized" -body (Read-Template "unauthorized")
}
