let images=[],exportsReady={},engine,example;
const message=s=>el('message').textContent=s;
async function init(){
  const [py,code]=await Promise.all([loadPyodide({indexURL:location.origin+'/'}),fetch('/engine.json').then(r=>r.json())]);
  py.FS.mkdir('invoice_review');
  for(const [name,source] of Object.entries(code.modules)) py.FS.writeFile('invoice_review/'+name+'.py',source);
  py.runPython(code.bridge);
  return py.globals.get('handle');
}
async function readInvoice(file){
  if(!file.size||file.size>15*1024*1024) throw Error('Select a nonempty invoice up to 15 MiB.');
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer())),b=>b.toString(16).padStart(2,'0')).join('');
  let pdf,worker,bitmap;
  const pages=[],urls=[];
  try {
    if(/\.pdf$/i.test(file.name)){
      const lib=await import('/pdf.min.mjs');
      lib.GlobalWorkerOptions.workerSrc='/pdf.worker.min.mjs';
      pdf=await lib.getDocument({data:await file.arrayBuffer(),isEvalSupported:false}).promise;
      if(pdf.numPages>8)throw Error('Select up to eight pages.');
    }else{
      if(!/\.(png|jpe?g)$/i.test(file.name))throw Error('Choose PDF, PNG or JPEG.');
      bitmap=await createImageBitmap(file);
      if(bitmap.width*bitmap.height>24000000)throw Error('Select a scan under 24 megapixels.');
    }
    for(let n=1;n<=(pdf?.numPages||1);n++){
      message('Reading page '+n+' of '+(pdf?.numPages||1)+'…');
      const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
      const src=pdf?await pdf.getPage(n):null;
      const original=src?src.getViewport({scale:1}):bitmap;
      const scale=Math.min(src?2.5:1,2200/Math.max(original.width,original.height));
      canvas.width=Math.ceil(original.width*scale);canvas.height=Math.ceil(original.height*scale);
      const {width:w,height:h}=canvas;
      ctx.fillStyle='white';ctx.fillRect(0,0,w,h);
      if(src)await src.render({canvasContext:ctx,viewport:src.getViewport({scale})}).promise;
      else ctx.drawImage(bitmap,0,0,w,h);
      urls.push(URL.createObjectURL(await new Promise(resolve=>canvas.toBlob(resolve,'image/png'))));
      if(el('enhance-scan').checked){ctx.filter='grayscale(1) contrast(130%)';ctx.drawImage(canvas,0,0);ctx.filter='none'}
      worker??=await Tesseract.createWorker('eng',1,{workerPath:location.origin+'/worker.min.js',corePath:location.origin+'/',langPath:location.origin,gzip:false,workerBlobURL:false});
      await worker.setParameters({tessedit_pageseg_mode:'6'});
      const {data}=await worker.recognize(canvas,{}, {blocks:true});
      const words=(data.blocks||[]).flatMap(b=>b.paragraphs.flatMap(p=>p.lines.flatMap(l=>l.words))).filter(o=>o.text.trim()).map(o=>{
        const {x0,y0,x1,y1}=o.bbox;
        return {text:o.text,box:[x0/w,y0/h,x1/w,y1/h],confidence:Math.max(0,Math.min(1,o.confidence/100))};
      });
      pages.push({number:n,image:'page-'+n+'.png',width:w,height:h,words,engine:'Tesseract.js 6 English',rotation:0,blank:!words.length,low_resolution:w<750});
    }
    return {urls,payload:{name:file.name,digest,method:el('method').value,pages}};
  }catch(error){urls.forEach(u=>URL.revokeObjectURL(u));throw error}
  finally{await worker?.terminate();await pdf?.destroy();bitmap?.close()}
}
async function request(url,options){
  message('Loading the review engine…');
  engine??=await init();
  const scan=options.body instanceof File?await readInvoice(options.body):null;
  const result=JSON.parse(engine(scan?JSON.stringify(scan.payload):options.body));
  message('');
  if(result.error){scan?.urls.forEach(u=>URL.revokeObjectURL(u));throw Error(result.error)}
  if(scan){images.forEach(u=>URL.revokeObjectURL(u));images=scan.urls}
  exportsReady=result.exports;
  return {id:result.document.source.sha256,...result.document};
}
el('example').onclick=async()=>{
  if(pending || el('process').disabled || el('example').disabled)return;
  el('example').disabled=true;
  el('workspace').inert=true;
  el('file').disabled=true;
  el('process').disabled=true;
  try{
    const response=await fetch('/example.png');
    if(!response.ok)throw Error('Example unavailable.');
    example=new File([await response.blob()],'Cedar-Paper.png',{type:'image/png'});
    el('process').disabled=false;
    el('file').value='';
    el('upload').dispatchEvent(new Event('submit',{cancelable:true}));
  }catch(e){message(e.message);el("example").disabled=false;el("process").disabled=false}
};
