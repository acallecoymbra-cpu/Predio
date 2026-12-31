// Recorrido completo en un navegador real, para ejecutar con Playwright (recibe `page`).
// Antes: DATOS_DIR=renders/datos-prueba PANEL_CLAVE=prueba-local PUERTO=4181 node servidor/index.mjs
async (page) => {
  const url = 'http://localhost:4181', clave = 'prueba-local', fotos = 'C:/dev/Predio/renders';
  const mal = [], paso = [], ok = (c, t) => (c ? paso : mal).push(t); page.on('pageerror', e => mal.push('Error: ' + e)); page.on('console', m => m.type() === 'error' && !/401/.test(m.text()) && mal.push('Consola: ' + m.text()));
  const foto = n => fotos && page.screenshot({ path: `${fotos}/${n}.png` });
  await page.setViewportSize({ width: 1366, height: 768 }); await page.goto(url); await page.waitForSelector('#carga.fin', { state: 'attached' }); ok(await page.locator('.celda').count() === 40, '40 unidades en el tablero');
  await page.click('[data-d="1"]'); ok(await page.locator('.celda:not(.fuera)').count() === 8, 'el filtro de 1 dormitorio deja 8'); await page.click('[data-d="0"]');
  await page.click('[data-u="7D"]'); await page.waitForTimeout(1500); ok(/7D/.test(await page.locator('#ficha h1').innerText()), 'abre la ficha 7D'); ok(page.url().endsWith('#7D'), 'el enlace lleva la unidad'); await foto('p-ficha');
  const h = decodeURIComponent(await page.getAttribute('#wa', 'href')); ok(/7D/.test(h) && /Bs/.test(h) && /m²/.test(h), 'WhatsApp lleva unidad, precio y superficie');
  await page.goBack(); ok(await page.locator('#lista').isVisible(), 'el botón atrás vuelve a la lista');
  await page.goto(url + '/panel'); await page.fill('#clave', clave); await page.click('#entrada button'); await page.waitForSelector('#panel:not([hidden])'); ok(await page.locator('#filas tr').count() === 40, 'el panel muestra 40 filas'); await foto('p-panel');
  const f = page.locator('tr[data-u="7D"]'), antes = await f.locator('input').inputValue(), est = await f.locator('select').inputValue(); await f.locator('input').fill('1.234.000'); await f.locator('select').selectOption('reservado'); await page.click('#ok'); await page.waitForFunction(() => /Listo/.test(document.querySelector('#dice').textContent));
  const u = (await (await page.request.get(url + '/api/datos')).json()).unidades.find(q => q.codigo === '7D'); ok(u.precio === 1234000 && u.estado === 'reservado', 'el cambio del panel llega a la página');
  await page.click('#pegar'); await page.fill('#texto', `unidad\tprecio\testado\n7D\t${antes}\t${est}`); await page.click('#leer'); await page.click('#ok'); await page.waitForFunction(() => document.querySelector('#ok').disabled && /Listo/.test(document.querySelector('#dice').textContent)); ok(await f.locator('input').inputValue() === antes, 'pegar desde Excel restaura el precio');
  await page.fill('#texto', '99Z\t5\tvendido'); await page.click('#leer'); ok(/línea 1/.test(await page.locator('#dice').innerText()), 'avisa qué línea pegada está mal');
  await page.click('#salir'); await page.waitForSelector('#entrada:not([hidden])', { timeout: 5000 }); ok((await page.request.get(url + '/api/panel')).status() === 401, 'cierra la sesión también en el servidor');
  for (const [w, a] of [[390, 844], [360, 640], [820, 1100], [1920, 1080]]) { await page.setViewportSize({ width: w, height: a }); await page.goto(url + '/#7A'); await page.waitForSelector('#carga.fin', { state: 'attached' }); await page.waitForTimeout(700); const s = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(s <= 0, `sin desborde a ${w}px`); await foto('p-' + w); }
  return { mal, paso };
}
