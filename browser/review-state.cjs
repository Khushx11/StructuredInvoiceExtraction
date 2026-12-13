const assert = require('node:assert/strict');
const test = require('node:test');
const vm = require('node:vm');
const fs = require('node:fs');

for (const source of ['invoice_review/static/app.js','build/app.js']) {
  test(source+' blocks approval on rejected edits and shows the saved amount', async () => {
    const controls = new Map();
    const get = id => {
      if(!controls.has(id)) controls.set(id,{addEventListener(){}});
      return controls.get(id);
    };
    const context = vm.createContext({document:{getElementById:get}});
    const run = code => vm.runInContext(code,context);
    run(fs.readFileSync(source,'utf8'));
    run(`
      active={id:'fixture',revision:0,current:{header:{total:{value:'66.00'}}}};
      render=()=>{el("amount").value=find("header.total").value;};
      request=async()=>{throw new Error("Unsupported amount");};
    `);
    const reject=()=>run('mutate("correct",{path:"header.total",value:"invalid"})');
    await reject();
    assert.equal(get('amount').value,'66.00');
    assert.equal(get('approve').disabled,true);
    assert.equal(get('keep-saved').hidden,false);
    await run('mutate("approve")');
    assert.match(get('review-message').textContent,/rejected fields/);
    get('keep-saved').onclick();
    assert.equal(get('approve').disabled,false);
    await reject();
    await run(`
      request=async()=>({id:"fixture",revision:1,current:{header:{total:{value:"67.00"}}}});
      mutate("correct",{path:"header.total",value:"67.00"});
    `);
    assert.equal(get('amount').value,'67.00');
    assert.equal(get('approve').disabled,false);
    assert.equal(get('keep-saved').hidden,true);
  });
}
