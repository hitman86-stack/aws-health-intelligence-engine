param(
    [string]$Region = "ap-south-1",
    [string]$EventFile = ".\events\demo_aws_health_event.json"
)

$ErrorActionPreference = "Stop"
$event = Get-Content $EventFile -Raw | ConvertFrom-Json
$event.id = [guid]::NewGuid().ToString()
$event.time = [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")
$event.detail.communicationId = "demo-$([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())"
$detail = $event.detail | ConvertTo-Json -Depth 30 -Compress
$request = @{ Entries = @(@{ Source = "demo.health"; DetailType = "Demo AWS Health Event"; Detail = $detail; EventBusName = "default" }) } | ConvertTo-Json -Depth 30
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText("$PWD\eventbridge-demo.json", $request, $utf8NoBom)
aws events put-events --region $Region --cli-input-json file://eventbridge-demo.json
