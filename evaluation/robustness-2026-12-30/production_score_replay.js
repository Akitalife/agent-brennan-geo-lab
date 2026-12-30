'use strict';
const fs=require('fs'),path=require('path'),a=require(path.resolve(process.argv[2],'geo-platform.js'));
const f=require('./synthetic_parsed_ledger.json'),d='example.com',q='widgets',url='https://example.com/widgets';
const agents=['Googlebot','bingbot','OAI-SearchBot','Claude-SearchBot','PerplexityBot'].map(agent=>({agent,allowed:true}));
const out=f.rows.map(({id,page})=>{const r=a.geoReadinessScore({domain:d,query:q,pages:[page],crawler_policy:[{url,agents}]},d,q);return {id,status:r.technicalStatus,score:r.technicalScore,overall:r.score,coverage:r.coverage,measured:r.measuredChecks,total:r.checks,raw:r.rawBounds,bounds:r.range,cap:r.cap,gates:r.groups.map(x=>[x.id,x.status])};});
fs.writeFileSync(path.join(__dirname,'synthetic_score_results.json'),JSON.stringify({schema:'geo-replay-score-v1',rubric:'0.6.2-beta',fictional:true,rows:out},null,2)+'\n');
