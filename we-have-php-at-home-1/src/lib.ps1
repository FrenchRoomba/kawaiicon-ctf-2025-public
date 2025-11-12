function Set-RequestVariables() {
    $global:METHOD = $env:REQUEST_METHOD

    Set-RequestCookies

    $global:PARAMS = [System.Web.HttpUtility]::ParseQueryString($env:QUERY_STRING)

    $agent = $env:HTTP_USER_AGENT
    if ($null -eq $agent) {
        $agent = ""
    }
    $global:AGENT = $agent

    if ($env:CONTENT_LENGTH -gt 0) {
        if ($null -eq $env:CONTENT_TYPE) {
            $global:CONTENT_TYPE = @("")
        } else {
            $global:CONTENT_TYPE = @($env:CONTENT_TYPE.Split(";") | ForEach-Object { $_.Trim() })
        }

        if ($global:CONTENT_TYPE -eq "multipart/form-data" -and $global:CONTENT_TYPE.Length -gt 1 -and $global:CONTENT_TYPE[1].StartsWith('boundary=')) {
            Set-BodyMultipartForm
        } elseif ($global:CONTENT_TYPE -eq "application/x-www-form-urlencoded") {
            Set-BodyForm
        } else {
            $global:BODY = Read-Body
        }
    }
}

function Set-RequestCookies() {
    $cookie = $env:HTTP_COOKIE
    if ($null -eq $cookie) {
        $cookie = ""
    }
    $global:COOKIES = @{}
    foreach ($pair in $cookie.Split(";")) {
        $parts = $pair.Split("=", 2)
        if ($parts.Length -eq 2) {
            $global:COOKIES[$parts[0].Trim()] = $parts[1].Trim()
        } else {
            $global:COOKIES[$parts[0].Trim()] = ""
        }
    }
}

function Set-BodyMultipartForm() {
    $form_data = Read-Body
    $boundary = "--" + $global:CONTENT_TYPE[1].Split('=', 2)[1].Trim()

    $global:FORM = @{}

    $parts = $form_data.Split($boundary)
    for ($i = 0; $i -lt ($parts.Length - 1); $i += 1) {
        $block = $parts[$i].Trim()
        $lines = @($block.Split("`n", 3) | ForEach-Object { $_.Trim() })
        
        if ($lines.Length -lt 3) {
            continue
        }
        if (-Not ($lines[0].StartsWith("Content-Disposition: form-data; name=`""))) {
            continue
        }
        
        $name = $lines[0].Split("Content-Disposition: form-data; name=`"", 2)[1].Split("`"")[0]
        
        if ($lines[1] -ne "") {
            continue
        }

        $value = $lines[2]

        $global:FORM[$name] = $value
    }
}

function Set-BodyForm() {
    $form_data = Read-Body
    $global:FORM = [System.Web.HttpUtility]::ParseQueryString($form_data)
}

function Read-Body() {
    $inputStream = [System.Console]::OpenStandardInput()

    $data = @();
    while ($true) {
        $chunk = [byte[]]::new(65536)
        $read = $inputStream.Read($chunk, 0, 65536)
        $data += $chunk
        if ($read -lt 65536) {
            $inputStream.Close()
            return [System.Text.Encoding]::UTF8.GetString($data)
        }
    }
}

function New-Session($username) {
    $sessid = (New-Guid).Guid
    $username | Out-File (Join-Path -Path "/opt/psweb/sessions/" -ChildPath $sessid)
    return $sessid
}

function Test-IsGuid($str) {
   $ObjectGuid = [System.Guid]::empty
   return [System.Guid]::TryParse($str, [System.Management.Automation.PSReference] $ObjectGuid)
}

function Get-Session() {
    $sessid = $global:COOKIES['PSSESSID']
    if ($null -eq $sessid -or -not (Test-IsGuid $sessid)) {
        return $null
    }

    $path = Join-Path -Path "/opt/psweb/sessions/" -ChildPath $sessid

    if (-not (Test-Path $path)) {
        return $null
    }

    return Get-Content $path
}

function Test-UserExists($username) {
    $users = Get-ChildItem /opt/psweb/users/
    $username = $username.ToLower()

    foreach ($u in $users) {
        if ($u.Name.ToLower().Equals($username)) {
            return $true
        }
    }

    return $false
}

function Test-Login($username, $pass) {
    if (-not (Test-UserExists $username)) {
        return $false
    }

    $hash = Get-Content (Join-Path -Path "/opt/psweb/users/" -ChildPath $username)
    $salt = $hash.Split('$')[2]
    $hash2 = openssl passwd -6 -salt $salt $pass

    return $hash -ceq $hash2
}

function Write-User($username, $pass) {
    openssl passwd -6 $pass | Out-File -FilePath (Join-Path -Path "/opt/psweb/users/" -ChildPath $username)
}

function Write-Response($status=$null, $cookies=$null, $delete_cookies=$null, $location=$null, $content_type=$null, $body=$null) {
    if ($null -eq $status) {
        Write-Host "Status: 200 OK"
    } else {
        Write-Host "Status: $status"
    }

    if ($null -ne $cookies) {
        foreach ($cookie in $cookies.Keys) {
            $value = $cookies[$cookie]
            Write-Host "Set-Cookie: $cookie=$value; HttpOnly; SameSite=Strict"
        }
    }

    if ($null -ne $delete_cookies) {
        foreach ($cookie in $delete_cookies) {
            Write-Host "Set-Cookie: $cookie=; Max-Age=0"
        }
    }

    if ($null -ne $location) {
        Write-Host "Location: $location"
    }

    if ($null -eq $content_type) {
        Write-Host "Content-Type: text/html"
    } else {
        Write-Host "Content-Type: $content_type"
    }

    Write-Host ""

    if ($null -ne $body) {
        Write-Host $body
    }
}

function Read-Template($template) {
    $base = Get-Content -Raw /opt/psweb/templates/base.tmpl
    $tmpl = Get-Content -Raw (Join-Path -Path /opt/psweb/templates/ -ChildPath "$template.tmpl")

    $sess = Get-Session
    if ($null -eq $sess) {
        $username = "Logged out"
        $action = '<a class="dropdown-item" href="/signup">Sign up</a><a class="dropdown-item" href="/login">Log in</a>'
    } else {
        $username = $sess
        $action = '<a class="dropdown-item" href="/logout">Log out</a>'
    }

    if ($sess -eq "admin") {
        $bar = '<li class="nav-item"><a class="nav-link" href="/flag">Flag</a></li>'
    } else {
        $bar = ''
    }

    $body = $base -f $bar, $username, $action, $tmpl

    return $body
}

function Test-BadChars($var) {
    $DISALLOWED = @(0x22, 0x26, 0x27, 0x2e, 0x2f, 0x27, 0x3c, 0x3e, 0x5c, 0x60, 0x7f)

    foreach ($c in $var.EnumerateRunes()) {
        if ($DISALLOWED.Contains($c.Value) -or $c.Value -lt 0x20) {
            return $true
        }
    }

    return $false
}
