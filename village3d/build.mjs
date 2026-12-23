// src/ 를 묶어 저장소 맨 위에 시골마을.html 한 파일로 만든다
import { build } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';
const r = await build({ entryPoints: ['src/main.js'], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false, legalComments: 'inline', charset: 'utf8' });
const js = r.outputFiles[0].text.replaceAll('</script', '<\\/script');
const html = readFileSync('src/page.html', 'utf8').replace('/*BUNDLE*/', () => js);
writeFileSync('../시골마을.html', html);
console.log('시골마을.html', (html.length / 1024).toFixed(0) + ' KB');
