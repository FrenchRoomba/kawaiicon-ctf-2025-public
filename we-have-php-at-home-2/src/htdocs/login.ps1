#!/usr/bin/pwsh

Import-Module /opt/psweb/lib.ps1

Set-RequestVariables

if ($null -eq $global:FORM) {
    Write-Response -body (Read-Template "login")
    Exit
}

if ($null -eq $global:FORM["username"] -or "" -eq $global:FORM["username"] -or $null -eq $global:FORM["password"] -or "" -eq $global:FORM["password"]) {
    Write-Response -status "400 Bad Request" -content_type "text/plain" -body "Missing username and/or password parameters"
    Exit
}

$username = $global:FORM["username"]
$password = $global:FORM["password"]

if (Test-BadChars $username) {
    Write-Response -status "400 Bad Request" -content_type "text/plain" -body "Username contains illegal characters"
    Exit
}

if (Test-Login $username $password) {
    $sessid = New-Session $username
    Write-Response -status "302 Found" -location "/" -cookies @{"PSSESSID"=$sessid}
} else {
    Write-Response -status "302 Found" -location "/login?incorrect"
}
