param([Parameter(Mandatory=$true)][string]$JobsFile,[Parameter(Mandatory=$true)][string]$ResultFile)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$jobs = Get-Content -LiteralPath $JobsFile -Raw -Encoding UTF8 | ConvertFrom-Json
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$result = @{}
try {
    $voices = @($synth.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'en' })
    if ($voices.Count -eq 0) { throw 'No installed English desktop TTS voice. Enable an English speech voice in Windows settings (or use eSpeak). No placeholder audio will be generated.' }
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(22050, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
    foreach ($job in $jobs) {
        $match = @($voices | Where-Object { $_.VoiceInfo.Culture.Name -ieq $job.voice })
        if ($match.Count -eq 0) { $match = $voices }
        $voice = $match[0].VoiceInfo
        $synth.SelectVoice($voice.Name)
        $synth.Rate = -1
        $synth.Volume = 100
        $synth.SetOutputToWaveFile([string]$job.path, $format)
        try { $synth.Speak([string]$job.text) } finally { $synth.SetOutputToNull() }
        $result[[string]$job.id] = $voice.Name + ' (' + $voice.Culture.Name + ')'
    }
    $result | ConvertTo-Json -Depth 3 -Compress | Set-Content -LiteralPath $ResultFile -Encoding UTF8
} finally { $synth.Dispose() }
