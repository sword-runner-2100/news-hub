// Dependency-free integration of the site's own inline functions with in-memory browser storage and an offline read-only fixture.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const page = fs.readFileSync(require('node:path').join(__dirname,'..','index.html'),'utf8');
const history=['2012-07-01','2026-04-01','2026-10-01',...Array.from({length:30},(_,i)=>
  new Date(Date.UTC(2026,11,i)).toISOString().slice(0,10)
)].map(date=>({date,peak:10,avg:10,n:1}));
const take=(a,b)=>page.slice(page.indexOf(a),page.indexOf(b,page.indexOf(a)+a.length));
const site=[
  take('/* <<<STEAM_DATA_START','/* <<<STEAM_DATA_END'),
  take('/* <<<STEAM_CATALOG_START','/* <<<STEAM_CATALOG_END'),
  take('const K = {items:', 'const LEGACY_STEAM_KEY')+take('const LEGACY_STEAM_KEY',';')+';',
  take('function fmtN(n)','/* ---------------- 图表悬浮气泡'),
  take('/* ---------------- Steam 添加 / 删除游戏','if(gdlg){'),
  take('function exportJSON()', 'function csvCell'),
  'this.db=STEAM_DATA; this.makeUrl=STEAM_LOOKUP; this.key=K.steam;'
].join('\n');
function create(box = new Map()){
  const elements = {};
  const get=id=> elements[id]??={value:'',open:false,hasAttribute(){return false},innerHTML:'',textContent:'',hidden:false};
  const calls=[];
  const ctx={
    document:{hidden:false,addEventListener(){},querySelectorAll(){return []},querySelector(){return null},getElementById:get},
    window:{addEventListener(){}}, setInterval(){}, clearTimeout, setTimeout, AbortController,
    current:'steamPanel',initialized:new Set(), GCOLORS:['#0055cc'], steamRange:'7', $:get,
    esc:v=>String(v??'').replaceAll('<','&lt;'),stamp:v=>v,toast(){},bindChartTips(){},confirm:()=>true,
    readJSON:(key,init)=>box.has(key)?JSON.parse(box.get(key)):init,
    writeJSON:(key,obj)=>{box.set(key,JSON.stringify(obj));return true;},
    localStorage:{removeItem:key=>box.delete(key)},STATE:{},ITEMS:[],DATA_VERSION:'test',todayStr:()=>'',download:(_,s)=>{ctx.exported=s},
    fetch:async (url,options)=>{
      calls.push({url,options});
      const id=url.split('/').at(-1);
      return {ok:true,json:async()=>({appId:id,nameCn:'测试游戏',current:10,peak24h:10,allTimePeak:10,
        history,sampleAt:'2026-12-29T20:00:00Z',source:'SteamCharts'})};
    }};
  vm.runInNewContext(site,ctx);
  return {ctx,get,calls,box};
}
const tick=()=>new Promise(resolve=>setImmediate(resolve));
test('five UTC windows preserve sparse dates and include the first day of each range',()=>{
  const {ctx}=create();
  const end=Date.UTC(2026,11,29);
  const ages=[4100,730,365,364,270,180,179,30,29,7,6,2,0];
  const history=ages.map(age=>({date:new Date(end-age*86400000).toISOString().slice(0,10),peak:5,avg:5,n:1}));
  const game={history,daily:history.slice(-3)};
  for(const [range,count] of [[7,3],[30,5],[180,7],[365,10],['all',13]]){
    const rows=ctx.gameSeries(game,range);
    assert.deepEqual(Array.from(rows,r=>r.date),history.slice(-count).map(r=>r.date),String(range));
  }
  assert.deepEqual(ctx.gameSeries({daily:game.daily},'all'),game.daily);
});
test('old snapshots stay visible during a v2 refresh and are replaced by a versioned cache',async()=>{
  const id='730', key='wb_newshub_stats_v1:'+id;
  const {ctx,get,calls,box}=create();
  const cached={...ctx.db.games[0],appId:id,nameCn:'旧快照',sampleAt:'2026-12-29T20:00:00Z',source:'SteamCharts'};
  cached.history=history.slice(-31);
  box.set(ctx.key,JSON.stringify({ids:[id],hidden:[]}));
  box.set(key,JSON.stringify({at:Date.now(),data:cached}));
  ctx.steamRange='all';
  ctx.renderSteam();
  assert.match(get('gpanels').innerHTML,/旧快照/);
  assert.equal(ctx.steamSnapshot(id).game.limitedHistory,true);
  assert.equal(calls.length,1);
  assert.match(calls[0].url,/\/v2\/steam\/730$/);
  await tick();
  assert.match(get('gpanels').innerHTML,/测试游戏/);
  const updated=JSON.parse(box.get(key));
  assert.equal(updated.version,2);
  assert.deepEqual(updated.data.history,history);
  const next=create(box);
  next.ctx.renderSteam();
  assert.equal(next.calls.length,0);
  assert.equal(next.ctx.steamSnapshot(id).game.limitedHistory,false);
});
test('link handling and read-only fetch, refresh, error, remove',async()=>{
  const {ctx,get,calls,box}=create();
  const id='730', n=ctx.db.games.length;
  for(const input of [id,'https://steamdb.info/app/730/charts/','store.steampowered.com/app/730/CS2/','https://steamcharts.com/app/730?ref=x'])assert.equal(ctx.parseGameAppId(input),id);
  for(const input of ['https://notsteamdb.info/app/730','https://steamdb.info/sub/730','7300xx','steamdb.info/app/7300xx','0'])assert.equal(ctx.parseGameAppId(input),'');
  ctx.addGameFromCatalog(id);ctx.addGameFromCatalog(id);
  assert.equal(ctx.boardGameIds().size,n+1); assert.equal(calls.length,1); assert.equal(calls[0].url,ctx.makeUrl+id);
  assert.equal(calls[0].options.credentials,'omit');assert.equal(calls[0].options.headers,undefined);
  await tick();assert.match(get('gpanels').innerHTML,/测试游戏/);
  const game=ctx.visibleSteam().find(g=>g.appId===id);
  for(const [range,count] of [[7,7],[30,30],[180,31],[365,32],['all',33]]){
    assert.equal(ctx.gameSeries(game,range).length,count);
  }
  const next=create(box);next.ctx.renderSteam();
  assert.equal(next.calls.length,0);assert.equal(next.ctx.visibleSteam().length,n+1);
  next.ctx.fetch=async()=>{throw Error('offline')};await next.ctx.getSteamStats(id);
  assert.match(next.get('gpanels').innerHTML,/保留上次数据/);
  next.ctx.requestDeleteGame(id);assert.equal(next.ctx.visibleSteam().length,n);
  next.ctx.requestDeleteGame(next.ctx.db.games[0].appId);assert.equal(next.ctx.visibleSteam().length,n-1);
  next.ctx.restoreHiddenGames();assert.equal(next.ctx.visibleSteam().length,n);
});
test('old watchlists migrate without a credential, backups only contain IDs',()=>{
 const box = new Map([['wb_newshub_steam_v2',JSON.stringify({token:'SENSITIVE',pending:[{appId:'730',action:'add'}],hidden:['359550']})]]);
 const {ctx}=create(box);ctx.exportJSON();
 assert.ok(!ctx.exported.includes('SENSITIVE'));assert.ok(!box.has('wb_newshub_steam_v2'));
 assert.deepEqual(JSON.parse(ctx.exported).steam,{ids:['730'],hidden:['359550']});
});
test('failed additions, remove during request, and zero players are handled',async()=>{
 const {ctx,get}=create(); const id='999999';
 ctx.fetch=async()=>({ok:false,json:async()=>({error:'no_samples'})});
 ctx.addGameFromCatalog(id);await tick();assert.match(get('gpanels').innerHTML,/这款游戏暂无在线记录/);
 let resolve;ctx.fetch=()=>new Promise(r=>{resolve=r;});
 const load=ctx.getSteamStats(id);ctx.requestDeleteGame(id);resolve({ok:true,json:async()=>({appId:id,current:50,source:'Steam',history:[],sampleAt:new Date().toISOString()})});await load;
 assert.ok(!ctx.boardGameIds().has(id));assert.equal(ctx.steamSnapshot(id),null);
 const live=ctx.asSteamGame({appId:id,current:0,source:'Steam',history:[],sampleAt:new Date().toISOString()},id);
 assert.equal(live.current,0);assert.equal(live.peak24h,null);assert.equal(live.liveOnly,true);
});
