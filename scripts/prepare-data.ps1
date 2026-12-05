param([string]$Source=(Join-Path $PSScriptRoot '..\data\handover\03_统计结果'), [string]$RawSource=(Join-Path $PSScriptRoot '..\data\raw\all_nine_cities.csv'))
$ErrorActionPreference='Stop'
$target=Join-Path $PSScriptRoot '..\public\data\dashboard.json'
$tables=@{}
foreach($name in @('topic_display_catalog_review_consolidated','frontend_city_month_topic','city_coverage','monthly_coverage','city_handling_stats','city_topic_handling_stats','backtest_comparison_deduplicated')) {
 $tables[$name]=@(Import-Csv -Encoding UTF8 -LiteralPath (Join-Path $Source "$name.csv"))
}
$tables['documents']=@(Import-Csv -Encoding UTF8 -LiteralPath (Join-Path $Source 'document_topics.csv') | Select-Object record_id,city,timestamp,category,domain,title_prepared,model_text,source_url,state,reply_at,handle_hours,topic_id)
if($tables.documents.Count -ne 3220){throw 'Expected 3220 handover records'}
# Optional raw data supplements details only; handover labels and statistics remain authoritative.
$rawFile=if(Test-Path -LiteralPath $RawSource){Get-Item -LiteralPath $RawSource}else{$null}
if($rawFile){
 $rawMap=@{}; foreach($r in (Import-Csv -Encoding UTF8 -LiteralPath $rawFile.FullName)){$rawMap[$r.record_id]=$r}
 foreach($d in $tables.documents){if($rawMap.ContainsKey($d.record_id)){$r=$rawMap[$d.record_id];$d|Add-Member -NotePropertyName content_original -NotePropertyValue $r.content_clean;$d|Add-Member -NotePropertyName reply_original -NotePropertyValue $r.reply_clean;$d|Add-Member -NotePropertyName reply_org -NotePropertyValue $r.reply_org_clean}}
}
$tables['meta']=@{source='上一位交接成果 / 民生诉求分析';period='2025.12 — 2026.05';model='bge_leaf_ms5_seed42_v1'}
$tables | ConvertTo-Json -Depth 8 -Compress | Set-Content -LiteralPath $target -Encoding utf8
Write-Output "Exported $($tables.documents.Count) records to $target"

