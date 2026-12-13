import {loadPyodide} from 'pyodide';
import {createWorker} from 'tesseract.js';
import {readFileSync as read} from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const py=await loadPyodide();
const code=JSON.parse(read('build/engine.json','utf8'));
py.FS.mkdir('invoice_review');
for(const [name,source] of Object.entries(code.modules))py.FS.writeFile('invoice_review/'+name+'.py',source);
py.runPython(code.bridge);
const handle=py.globals.get('handle');
const worker=await createWorker('eng',1,{langPath:process.cwd()+'/build',gzip:false,cacheMethod:'none'});
try{
 await worker.setParameters({tessedit_pageseg_mode:'6'});
 const image=read('browser/example.png');
 const {data}=await worker.recognize(image,{}, {blocks:true});
 const words=data.blocks.flatMap(b=>b.paragraphs.flatMap(p=>p.lines.flatMap(l=>l.words))).map(({text,bbox:o,confidence})=>({text,box:[o.x0/1280,o.y0/1440,o.x1/1280,o.y1/1440],confidence:confidence/100}));
 const run=x=>JSON.parse(handle(JSON.stringify(x)));
 const result=run({method:'layout',name:'example.png',digest:createHash('sha256').update(image).digest('hex'),pages:[{number:1,engine:'Tesseract.js 6 English',words,width:1280,height:1440,image:'page-1.png',rotation:0,blank:false,low_resolution:false}]});
 console.log(data.text,JSON.stringify(result.document.current.header.total),result.document.current.line_items.length);
 assert.equal(result.document.status,'review'); assert.equal(result.document.current.header.total.value,'66.00'); assert.equal(result.document.current.line_items.length,2);
 const edited=run({operation:'correct',path:'header.invoice_number',value:'CP-2026-146',revision:0});
 assert.equal(edited.document.revision,1);
 const approved=run({operation:'approve',note:'Reviewed fictional test invoice',revision:1});
 assert.equal(JSON.parse(approved.exports.json).status,'approved');
 assert(approved.exports.csv.includes('Notebook,2,15.00,30.00'));
 assert(approved.exports.csv.includes('Folders,3,10.00,30.00'));
 console.log(approved.exports.csv);
} finally {await worker.terminate()}
