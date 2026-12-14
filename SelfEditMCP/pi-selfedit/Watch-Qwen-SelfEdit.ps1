$Host.UI.RawUI.WindowTitle = 'Qwen 4 SelfEdit - Pi'
$root = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $root
$log = Join-Path $PSScriptRoot 'pi-edit-smoke.jsonl'
$seen = 0
$done = $false
$until = (Get-Date).AddMinutes(4)
Write-Host 'Qwen 4 / Pi - live MCP activity'
while (!$done -and (Get-Date) -lt $until) {
    $rows = @(Get-Content -LiteralPath $log -ErrorAction SilentlyContinue)
    foreach ($line in ($rows | Select-Object -Skip $seen)) {
        try { $event = $line | ConvertFrom-Json } catch { continue }
        switch ($event.type) {
            'tool_execution_start' { Write-Host ("Calling " + $event.toolName) }
            'tool_execution_end' {
                Write-Host ("Result from " + $event.toolName)
                $event.result.content | ForEach-Object { if ($_.text) { Write-Host $_.text } }
            }
            'message_end' {
                if ($event.message.role -eq 'assistant') {
                    $event.message.content | Where-Object type -eq 'text' | ForEach-Object { Write-Host $_.text }
                }
            }
            'agent_settled' { $done = $true }
        }
    }
    $seen = $rows.Count
    if (!$done) { Start-Sleep -Seconds 1 }
}
if ($done) {
    & (Join-Path $PSScriptRoot 'Run-Qwen-SelfEdit.bat')
} else {
    Write-Host 'The current turn is still open. Resume the saved session with Run-Qwen-SelfEdit.bat after it finishes.'
    Read-Host 'Press Enter to close'
}
