import fs from 'node:fs';
import assert from 'node:assert/strict';
const d=JSON.parse(fs.readFileSync(new URL('../public/data/dashboard.json',import.meta.url),'utf8').replace(/^\uFEFF/,''));
assert.equal(d.documents.length,3220);assert.equal(new Set(d.documents.map(r=>r.record_id)).size,3220);
assert.equal(d.documents.filter(r=>r.topic_id==='-1').length,1215);
assert.equal(d.topic_display_catalog_review_consolidated.filter(r=>r.topic_id!=='-1').length,26);
assert.equal(d.city_handling_stats.reduce((n,r)=>n+ +r.valid_duration_count,0),2980);
for(const r of d.frontend_city_month_topic){const scope=d.documents.filter(x=>x.city===r.city&&x.timestamp.startsWith(r.message_month));assert.equal(scope.length,+r.denominator);assert.equal(scope.filter(x=>x.topic_id===r.topic_id).length,+r.count);assert.ok(Math.abs(+r.share-(+r.count/+r.denominator))<1e-10)}
for(const r of d.topic_display_catalog_review_consolidated)assert.equal(d.documents.filter(x=>x.topic_id===r.topic_id).length,+r.document_count);
console.log('PASS: 3220 unique records, 26 topics, 1215 unassigned, 2980 valid intervals; all 1458 city-month-topic groups match handover counts, denominators and shares.');
