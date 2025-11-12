#!/usr/bin/pwsh

Import-Module /opt/psweb/lib.ps1

Set-RequestVariables

Write-Response -status "302 Found" -location "/" -delete_cookies @("PSSESSID")