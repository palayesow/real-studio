import { chromium } from 'playwright';
import { createServer } from 'vite';
import assert from 'node:assert/strict';
const server=await createServer({server:{host:'127.0.0.1',port:4173,strictPort:true}});
await server.listen();
let browser;
try {
 browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:640,height:480}});
 await page.goto('http://127.0.0.1:4173/tests/view.html');
 await page.waitForFunction(()=>window.result!==undefined,{},{timeout:30000});
 const result=await page.evaluate(()=>window.result);
 assert.equal(result.ok,true,JSON.stringify(result));
 await page.screenshot({path:'artifacts/three.png'});
} finally {await browser?.close();await server.close();}
