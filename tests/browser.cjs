/* Run with PLAYWRIGHT_MODULE pointing to playwright or an existing playwright-core package. */
const engines = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const browserName=process.env.BROWSER || 'chromium';
const fs=require('node:fs');
const assert = require('node:assert/strict');
const base = process.env.PREVIEW_URL || 'http://127.0.0.1:8765/';
(async () => {
  const browser = await engines[browserName].launch({headless:true, executablePath:browserName==='chromium' ? process.env.CHROMIUM_PATH || undefined : undefined});
  const context = await browser.newContext();
  const errors = [], forbidden = [];
  await context.route('**/*', route => {
    const url = route.request().url();
    if (url.startsWith(base)) return route.continue();
    forbidden.push(new URL(url).hostname);
    return route.abort();
  });
  await context.addInitScript(() => {
    window.__matrixDraws=0;
    const original=CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText=function(...args){window.__matrixDraws++;return original.apply(this,args);};
  });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  let pages = 0;
  for (const locale of ['', ...['zh-Hant','zh-Hans','ja','ko','de','fr','es','hi'].map(x=>'locales/'+x+'/')]) {
    for (const file of ['index','about','skills','projects','resume','contact','admin']) {
      const response = await page.goto(base + locale + file + '.html');
      assert.equal(response.status(),200);
      assert.equal(await page.locator('h1').count(),1);
      assert.equal(await page.locator('html').getAttribute('lang'),locale ? locale.split('/')[1] : 'en');
      for (const width of [320,375,412,768,1024,1440,1920]) {
        await page.setViewportSize({width,height:900});
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1), `Overflow: ${locale}${file}, ${width}`);
      }
      assert.equal(await page.locator('[href*="blog.html"], .boot-widget, .boot-step, .terminal-widget, #terminal-form').count(),0);
      if (process.env.AXE_PATH) {
        await page.addScriptTag({path:process.env.AXE_PATH});
        const result=await page.evaluate(async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}}));
        if(result.violations.length) {fs.writeFileSync('/tmp/portfolio-axe-failure.json',JSON.stringify(result.violations,null,2));throw new Error('Accessibility violations: '+locale+file+' '+result.violations.map(v=>v.id).join(','));}
      }
      pages++;
    }
  }
  console.log(`PASS ${pages} pages × 7 viewport widths; headings and locale attributes`);
  await page.setViewportSize({width:1440,height:1000});
  await page.goto(base+'index.html');
  await page.waitForFunction(() => window.__matrixDraws > 0);
  await page.screenshot({path:'/tmp/portfolio-home-desktop.png',fullPage:true});
  await page.locator('#motion-toggle').click();
  assert.ok(await page.locator('html').evaluate(el => el.classList.contains('motion-paused')));
  await page.reload();
  assert.equal(await page.locator('#motion-toggle').getAttribute('aria-pressed'),'true');
  const pausedDraws=await page.evaluate(() => window.__matrixDraws);
  await page.waitForTimeout(120);
  assert.equal(await page.evaluate(() => window.__matrixDraws),pausedDraws);
  await page.locator('#motion-toggle').click();
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(() => document.documentElement.classList.contains('motion-paused'));
  await page.emulateMedia({reducedMotion:'no-preference'});
  // No listener/path accumulation after repeated resize.
  for (let i=0;i<8;i++) await page.setViewportSize({width:1200+i*10,height:900});
  assert.equal(await page.locator('#connectors path').count(),3);
  await page.locator('nav a[href="skills.html"]').click();
  assert.equal(await page.locator('.skill-node').count(),28);
  await page.locator('#skill-search').fill('brcmfmac');
  assert.ok(await page.locator('.skill-node:visible').count()>0);
  await page.locator('#skill-search').fill('nonexistent skill zzzz');
  assert.equal(await page.locator('.skill-node:visible').count(),0);
  assert.ok(await page.locator('#skill-empty').isVisible());
  await page.locator('#skill-search').fill('');
  await page.locator('#skill-category').selectOption('kernel');
  assert.equal(await page.locator('.skill-node:visible').count(),7);
  await page.locator('#yocto summary').focus(); await page.keyboard.press('Enter');
  assert.ok(await page.locator('#yocto').getAttribute('open') !== null);
  await page.waitForFunction(() => document.querySelectorAll('#pcb-traces path').length>0);
  await page.locator('#language').selectOption('zh-Hant');
  await page.waitForURL('**/locales/zh-Hant/skills.html');
  assert.equal(await page.evaluate(() => localStorage.getItem('portfolio.language')),'zh-Hant');
  await page.goto(base+'contact.html');
  await page.locator('#message').fill('Draft stays available');
  assert.match(await page.locator('#mail-note').textContent(),/does not send or queue/);
  assert.equal(await page.locator('input[type=password]').count(),0);
  await page.goto(base+'projects.html');
  await page.route('https://api.github.com/**', route => route.fulfill({status:429,contentType:'application/json',body:'{}'}));
  await page.locator('.repo-load').first().click();
  await page.waitForFunction(() => document.querySelector('.repo-result').textContent.includes('unavailable'));
  assert.equal(await page.locator('.repo-load').first().isEnabled(),true);
  await page.route('https://api.github.com/**', route => route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({pushed_at:'2026-01-02T00:00:00Z'})}));
  await page.locator('.repo-load').first().click();
  await page.waitForFunction(() => document.querySelector('.repo-result').textContent.includes('2026'));
  console.log('PASS professional content, motion preferences, connector lifecycle, skills keyboard/search/filter, language persistence, mocked GitHub success/failure');
  await page.goto(base+'resume.html');
  await page.emulateMedia({media:'print'});
  assert.equal(await page.locator('.v2-header').isVisible(),false);
  if(browserName==='chromium') await page.pdf({path:'/tmp/portfolio-resume.pdf',format:'A4'});
  const touch = await browser.newContext({viewport:{width:375,height:812},hasTouch:true,isMobile:browserName!=='firefox'});
  await touch.route('**/*', route => route.request().url().startsWith(base) ? route.continue() : route.abort());
  await touch.addInitScript(() => {
    window.__circuitStrokes=0;
    const stroke=CanvasRenderingContext2D.prototype.stroke;
    CanvasRenderingContext2D.prototype.stroke=function(...args){window.__circuitStrokes++;return stroke.apply(this,args);};
  });
  const mobile = await touch.newPage();
  await mobile.goto(base+'skills.html');
  await mobile.locator('#yocto summary').tap();
  assert.ok(await mobile.locator('#yocto').getAttribute('open') !== null);
  await mobile.goto(base+'index.html');
  await mobile.locator('.processor').tap();
  await mobile.waitForFunction(() => window.__circuitStrokes>0);
  await mobile.evaluate(() => scrollTo(0,0));
  await mobile.screenshot({path:'/tmp/portfolio-home-mobile.png',fullPage:true});
  const noJS = await browser.newContext({javaScriptEnabled:false});
  const staticPage = await noJS.newPage();
  await staticPage.goto(base+'locales/hi/skills.html');
  await staticPage.locator('#yocto summary').click();
  assert.ok(await staticPage.locator('#yocto .skill-description').isVisible());
  await staticPage.locator('nav a[href="projects.html"]').click();
  assert.equal(await staticPage.locator('.case-study').count(),7);
  const denied = await browser.newContext();
  await denied.addInitScript(() => { Object.defineProperty(window,'localStorage',{get(){throw new Error('Storage blocked');}}); });
  const deniedPage=await denied.newPage();
  const deniedErrors=[];deniedPage.on('pageerror',e=>deniedErrors.push(e.message));
  await deniedPage.goto(base+'index.html');
  await deniedPage.locator('#motion-toggle').click();
  await deniedPage.locator('#language').selectOption('hi');
  await deniedPage.waitForURL('**/locales/hi/index.html');
  assert.deepEqual(deniedErrors,[]);
  console.log('PASS touch expansion, pointer interaction, print PDF, no-JS content/navigation and blocked storage');
  await page.emulateMedia({media:'screen'});
  for(const section of ['skills','projects','resume']) {
    await page.goto(base+section+'.html');
    if(section==='skills')await page.locator('#yocto summary').click();
    if(section==='projects')await page.locator('#eaedk summary').click();
    await page.screenshot({path:'/tmp/portfolio-'+section+'.png',fullPage:true});
  }
  await mobile.goto(base+'index.html');
  await mobile.locator('#menu-toggle').tap();
  assert.equal(await mobile.locator('#menu-toggle').getAttribute('aria-expanded'),'true');
  await mobile.locator('nav a[href="about.html#experience"]').tap();
  await mobile.waitForURL('**/about.html#experience');
  await page.goto(base+'contact.html');
  await page.locator('#chat-launch').click();
  assert.equal(await page.locator('#chat-form').isVisible(),false);
  await page.screenshot({path:'/tmp/portfolio-chat-disabled.png'});
  // Simulate the approved API contract; never contact Telegram or private services.
  let messages=[], fails=true;
  await page.route('**/js/chat-config.js',r=>r.fulfill({contentType:'application/javascript',body:'window.PORTFOLIO_CHAT={enabled:true,endpoint:"'+base.replace(/\/$/,'')+'/mock-chat"};'}));
  await page.route('**/mock-chat/**',r=>{
    const req=r.request(),url=req.url();
    const data=req.postDataJSON();
    if(url.endsWith('/sessions'))return r.fulfill({json:{token:'mock-visitor-capability'}});
    if(req.method()==='POST') {
      if(fails){fails=false;return r.fulfill({status:502,json:{error:'delivery_failed'}});}
      messages=[{id:1,sender:'visitor',text:data.text,created:1700000000,status:'delivered'},{id:2,sender:'owner',text:'Owner reply',created:1700000001,status:'delivered'}];
      return r.fulfill({json:{id:1,status:'delivered'}});
    }
    if(req.method()==='DELETE'){messages=[];return r.fulfill({json:{ok:true}});}
    return r.fulfill({json:{messages}});
  });
  await page.reload();await page.locator('#chat-launch').click();
  await page.locator('#chat-name').fill('Recruiter');await page.locator('#chat-message').fill('<b>Conversation</b>');
  await page.locator('#chat-send').click();
  await page.waitForFunction(()=>document.querySelector('#chat-status').textContent.includes('unavailable'));
  assert.equal(await page.locator('#chat-message').inputValue(),'<b>Conversation</b>');
  await page.locator('#chat-send').click();
  await page.waitForFunction(()=>document.querySelector('#chat-messages').textContent.includes('Owner reply'));
  assert.equal(await page.locator('#chat-messages b').count(),0);
  await page.screenshot({path:'/tmp/portfolio-chat.png'});
  await page.reload();await page.locator('#chat-launch').click();
  await page.waitForFunction(()=>document.querySelector('#chat-messages').textContent.includes('Owner reply'));
  await page.locator('#chat-close').click();
  assert.equal(await page.locator('#chat-panel').isVisible(),false);
  console.log('PASS mobile menu, chat failure/draft retention, delivery, reply rendering, persistence and minimize');
  assert.deepEqual(errors,[],'Browser runtime errors');
  assert.deepEqual(forbidden,[],'Unexpected external request');
  await browser.close();
})().catch(error => {console.error(error);process.exit(1);});
