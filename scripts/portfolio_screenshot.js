// Portfolio card screenshot (E-035): the overview at 1440 x 810, light mode, real fonts, no scrollbar.
// Writes overview_full.png (2880 x 1620); resize to 800 x 450 for scott/images/screenshots/model-loop-lab.png.
// Google Fonts is served from local npm copies so the shot works without internet access.
const path0 = require('path');
// Node packages live in presentation/node_modules (npm install in presentation/, see package.json there).
const nm = path0.join(__dirname, '..', 'presentation', 'node_modules');
const { chromium } = require(path0.join(nm, 'playwright'));
const path = require('path'), fs = require('fs');
// Root folder holding scott/model-loop-lab/ as the build writes it (pass as first argument).
const root = process.argv[2] || path.join(__dirname, "root");
const fontCss = `
@font-face{font-family:'Newsreader';font-weight:200 800;font-style:normal;src:url(/__f/nr.woff2) format('woff2');}
@font-face{font-family:'Public Sans';font-weight:400;src:url(/__f/ps400.woff2) format('woff2');}
@font-face{font-family:'Public Sans';font-weight:600;src:url(/__f/ps600.woff2) format('woff2');}
@font-face{font-family:'Public Sans';font-weight:700;src:url(/__f/ps700.woff2) format('woff2');}`;
const fonts = {
  nr: nm + '/@fontsource-variable/newsreader/files/newsreader-latin-standard-normal.woff2',
  ps400: nm + '/@fontsource/public-sans/files/public-sans-latin-400-normal.woff2',
  ps600: nm + '/@fontsource/public-sans/files/public-sans-latin-600-normal.woff2',
  ps700: nm + '/@fontsource/public-sans/files/public-sans-latin-700-normal.woff2',
};
const types = {'.html':'text/html','.css':'text/css','.js':'application/javascript','.png':'image/png','.json':'application/json','.svg':'image/svg+xml','.ico':'image/x-icon'};
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 810 }, deviceScaleFactor: 2, colorScheme: 'light' });
  await page.route('**/*', async route => {
    const u = new URL(route.request().url());
    if (u.pathname.startsWith('/__f/')) return route.fulfill({ contentType: 'font/woff2', body: fs.readFileSync(fonts[path.basename(u.pathname, '.woff2')]) });
    if (u.hostname === 'fonts.googleapis.com') return route.fulfill({ contentType: 'text/css', body: fontCss });
    if (u.hostname === 'site.local') {
      let f = path.join(root, decodeURIComponent(u.pathname));
      if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
      if (fs.existsSync(f)) return route.fulfill({ contentType: types[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) });
      return route.fulfill({ status: 404, body: '' });
    }
    return route.abort();
  });
  await page.goto('http://site.local/scott/model-loop-lab/', { waitUntil: 'load' });
  await page.addStyleTag({ content: 'html{scrollbar-width:none}::-webkit-scrollbar{display:none}' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500); console.log('Fonts loaded:', await page.evaluate(() => [...document.fonts].filter(f => f.status == 'loaded').map(f => f.family).join(', ')));
  await page.screenshot({ path: 'overview_full.png' });
  await browser.close();
})();
