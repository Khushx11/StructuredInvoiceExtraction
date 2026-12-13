import {readFileSync as read,writeFileSync as write,copyFileSync as copy,mkdirSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
const text=file=>read(file,'utf8'), target='build/', assets='invoice_review/static/';
mkdirSync(target,{recursive:true});
for(const [dir,names] of Object.entries({
 'pdfjs-dist/build':['pdf.min.mjs','pdf.worker.min.mjs'],
 'pyodide':['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','pyodide-lock.json','python_stdlib.zip'],
 'tesseract.js/dist':['tesseract.min.js','worker.min.js'],
 'tesseract.js-core':['tesseract-core-lstm.wasm.js','tesseract-core-simd-lstm.wasm.js']
}))for(const name of names)copy('node_modules/'+dir+'/'+name,target+name);
write(target+'eng.traineddata',gunzipSync(read('node_modules/@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz')));
const modules={};
for(const mod of '__init__ geometry schema normalise headers line_items extract policy review reconcile export'.split(' '))modules[mod]=text('invoice_review/'+mod+'.py');
write(target+'engine.json',JSON.stringify({modules,bridge:text('browser/bridge.py')}));
copy(assets+'style.css',target+'style.css');
copy('browser/example.png',target+'example.png');
write(target+'index.html',text(assets+'index.html')
 .replace('<script defer src="/app.js"></script>','<script defer src="/pyodide.js"></script><script defer src="/tesseract.min.js"></script><script defer src="/app.js"></script>')
 .replace('Local workspace','Browser workspace')
 .replace('<form id="upload"', '<p>English PDF, PNG or JPEG · up to 8 pages and 15 MiB. Processing runs in this tab. Export before leaving. The first run downloads the recognition tools.</p><button type="button" id="example">Try a fictional invoice</button><form id="upload"')
 .replace('Try blur and contrast enhancement','Enhance contrast for OCR'));
const ui=text(assets+'app.js');
write(target+'app.js',ui.slice(0,ui.indexOf('async function request'))+text('browser/runtime.js')+'\n'+ui.slice(ui.indexOf('function showPage'))
 .replace('const url = endpoint() + "/page/" + page;', 'const url = images[page-1];')
 .replace('el(kind).href = endpoint() + "/export/" + kind;',`if (el(kind).href.startsWith("blob:")) URL.revokeObjectURL(el(kind).href);
    el(kind).removeAttribute("href");
    if (approved) {
      el(kind).download = "invoice-"+active.source.sha256.slice(0,8)+"."+kind;
      el(kind).href = URL.createObjectURL(new Blob([exportsReady[kind]],{type:kind==="csv"?"text/csv":"application/json"}));
    }`)
 .replace('const file = el("file").files[0];','const file = example || el("file").files[0]; example=null;')
 .replace('el("process").disabled = true;', 'el("workspace").hidden=true; el("example").disabled=true; el("process").disabled = true;')
 .replace('el("process").disabled = false;', 'el("example").disabled=false; el("process").disabled = false; if(active) el("workspace").hidden=false;'));
