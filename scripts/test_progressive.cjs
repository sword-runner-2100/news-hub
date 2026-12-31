// 可选浏览器回归：本机分块返回页面，验证视频数据后置不阻塞新闻与 Steam，且中断时仍可阅读新闻。
const http=require('node:http');
const fs=require('node:fs/promises');
const path=require('node:path');
const assert=require('node:assert/strict');
const {chromium}=require('playwright');

async function main(){
  const html=await fs.readFile(path.resolve(__dirname,'../index.html'),'utf8');
  const split=html.indexOf('</script>\n<script>\n/* <<<STEAM_CATALOG_START>>> */');
  assert.ok(split>0,'未找到主脚本与后置脚本的分界');
  const cut=split+'</script>'.length;
  const server=http.createServer((req,res)=>{
    const url=new URL(req.url,'http://127.0.0.1');
    res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'});
    res.write(html.slice(0,cut));
    if(url.searchParams.has('truncate')){ res.end(); return; }
    setTimeout(()=>res.end(html.slice(cut)), +(url.searchParams.get('hold')||1500));
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const base='http://127.0.0.1:'+server.address().port+'/';
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||undefined});
  try{
    const ctx=await browser.newContext({viewport:{width:390,height:844},locale:'zh-CN'});
    const errors=[];
    ctx.on('page',p=>p.on('pageerror',e=>errors.push(e.message)));
    ctx.setDefaultTimeout(4000);

    // 视频脚本尚未到达时，新闻已可阅读；直达视频页显示加载提示，到达后自动补齐。
    const p=await ctx.newPage();
    const started=Date.now();
    await p.goto(base,{waitUntil:'commit'});
    await p.waitForSelector('#timeline .item h3',{timeout:1000});
    assert.ok(Date.now()-started<1300,'新闻标题应在上半段到达后立即出现');
    assert.ok(await p.locator('#timeline .item h3').first().isVisible());
    assert.equal(await p.evaluate(()=>typeof YOUTUBE_DATA),'undefined');
    await p.locator('#sections a[href="#ytPanel"]').click();
    assert.match(await p.locator('#ytGrid').innerText(),/正在加载视频数据/);
    assert.equal(await p.locator('#ytSearch').isDisabled(),true);
    await p.waitForFunction(()=>typeof YOUTUBE_DATA!=='undefined'&&document.querySelectorAll('.yt-card').length>0);
    assert.equal(await p.locator('#ytSearch').isDisabled(),false);
    assert.equal(await p.locator('.yt-tools').getAttribute('inert'),null);
    await p.fill('#ytSearch',await p.evaluate(()=>YOUTUBE_DATA.videos[0].title.slice(0,8)));
    assert.ok(await p.locator('.yt-card').count()>0);

    // 视频数据被截断时给出降级提示，新闻与 Steam 面板仍可使用。
    const q=await ctx.newPage();
    await q.goto(base+'?truncate=1',{waitUntil:'load'});
    await q.waitForSelector('#timeline .item h3');
    await q.waitForFunction(()=>document.querySelector('#ytGrid .error'));
    assert.match(await q.locator('#ytGrid').textContent(),/视频数据未完整加载/);
    await q.locator('#sections a[href="#ytPanel"]').click();
    assert.match(await q.locator('#ytGrid').innerText(),/视频数据未完整加载/);
    await q.locator('#sections a[href="#steamPanel"]').click();
    assert.ok(await q.locator('#gpanels .gpanel').count()>0);

    assert.deepEqual(errors,[]);
    console.log('通过 · 视频后置加载、提前可读与中断降级');
  }finally{
    await browser.close();
    server.close();
  }
}
main().catch(err=>{console.error(err);process.exit(1);});
