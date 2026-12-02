const fs=require('fs'),path=require('path');
const {validar,MODELOS}=require('../src/engine/validator');const {construir}=require('../src/engine/timeline');
const RAIZ=path.resolve(__dirname,'..');
(async()=>{const id=process.argv[2];const ts=process.argv[3].split(',').map(Number);
const v=JSON.parse(fs.readFileSync(`data/${id}.json`));const marcas=JSON.parse(fs.readFileSync(`data/${id}.marcas.json`));
const tl=construir(v,{marcas});const dir=path.join(RAIZ,'src/templates',MODELOS[v.modelo]);
const sprite=fs.readFileSync(path.join(RAIZ,'assets/marca/corujinha_sprite.html'),'utf8');
const tmp=path.join(dir,'_foto.html');fs.writeFileSync(tmp,fs.readFileSync(path.join(dir,'index.html'),'utf8').replace('<!--CORUJINHA_SPRITE-->',sprite));
const {chromium}=require('playwright');const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('erro',e.message));
await p.addInitScript(([a,c])=>{window.VIDEO=a;window.TIMELINE=c;window.FALA=null},[v,tl]);
await p.goto('file://'+tmp+'?f=9x16');await p.waitForFunction('window.__pronto===true');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>window.__imagensProntas);
await p.addStyleTag({content:'.cj{visibility:hidden!important}.stage[data-formato="9x16"] .faixa{margin-right:480px!important}.stage[data-formato="9x16"] .progresso{padding-right:480px!important}.stage[data-formato="9x16"] .boa{right:auto!important;left:440px!important}.stage[data-formato="9x16"] .cena{padding-bottom:calc(var(--base) + 760px)!important}'});
console.log(tl.fases.map(f=>f.tipo+(f.item!=null?f.item:'')+':'+f.ini).join(' '));
for(const t of ts){await p.evaluate(x=>window.renderAt(x),t);await p.screenshot({path:`foto_${t}.png`});}
await b.close();fs.rmSync(tmp,{force:true});})();
