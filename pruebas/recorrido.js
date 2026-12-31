// Recorrido por dentro del departamento, con Playwright. Mismo servidor de prueba que pagina.js.
async (page) => {
  const U='http://localhost:4181', R='C:/dev/Predio/renders/', err=[], paso=[]; const ok=(c,t)=>(c?paso:err).push(t);
  page.on('pageerror',e=>err.push(String(e))); page.on('console',m=>m.type()==='error'&&err.push(m.text()));
  const donde=()=>page.locator('#donde').innerText(), llega=async t=>{await page.waitForFunction(t=>document.querySelector('#donde').textContent===t,t,{timeout:8000}); await page.waitForTimeout(700);};
  const visible=async()=>page.locator('#flechas button:not(.fuera)').count();
  await page.setViewportSize({width:1366,height:768}); await page.goto(U+'/#7A'); await page.reload(); await page.waitForSelector('#entrar'); ok(/Recorrer/.test(await page.locator('#entrar').innerText()),'botón Recorrer'); await page.locator('#planoU').screenshot({path:R+'r0.png'});
  await page.click('#entrar'); await llega('Sala'); ok(await page.locator('#flechas button').count()===2,'al entrar se ven las dos flechas'); await page.screenshot({path:R+'r1.png'});
  const caminar=async(id,n)=>{ await page.waitForTimeout(500); await page.click(`#flechas [data-ir=${id}]`); await llega(n); ok(true,'camina a '+n); };
  await caminar('pasillo','Pasillo'); await page.screenshot({path:R+'r2.png'}); await caminar('dorm1','Dormitorio 1'); await page.screenshot({path:R+'r3.png'}); await caminar('vestidor','Vestidor'); await caminar('bano1','Baño 1'); await page.screenshot({path:R+'r4.png'});
  await page.click('#mapa [data-ir=dorm2]'); await llega('Dormitorio 2'); ok(await page.locator('#mapa [aria-current]').getAttribute('data-ir')==='dorm2','el plano marca dónde estoy'); await page.screenshot({path:R+'r5.png'}); await caminar('pasillo','Pasillo'); await caminar('bano2','Baño 2'); await caminar('pasillo','Pasillo'); await caminar('cocina','Cocina y comedor');
  await page.keyboard.press('Escape'); ok(await page.locator('#ficha').isVisible(),'Escape vuelve a la ficha');
  await page.goto(U+'/#7C'); await page.reload(); await page.waitForSelector('#entrar'); await page.click('#entrar'); await llega('Sala'); await page.screenshot({path:R+'r6.png'}); await page.click('#salir');
  await page.goto(U+'/#7D'); await page.reload(); await page.waitForSelector('#entrar'); await page.click('#entrar'); await page.waitForTimeout(1500); ok(await page.locator('#guia').isHidden(),'el tipo D sigue con un solo punto'); await page.click('#salir');
  await page.setViewportSize({width:390,height:844}); await page.goto(U+'/#7A'); await page.reload(); await page.waitForSelector('#entrar'); await page.click('#entrar'); await llega('Sala'); await page.screenshot({path:R+'r7.png'}); await page.click('#verMapa'); await page.waitForTimeout(300); await page.screenshot({path:R+'r8.png'}); await page.click('#mapa [data-ir=vestidor]'); await llega('Vestidor'); ok(await page.locator('#mapa').isHidden(),'en celular el plano se cierra al elegir'); await page.screenshot({path:R+'r9.png'}); await page.click('#salir');
  return {err,paso}; }
