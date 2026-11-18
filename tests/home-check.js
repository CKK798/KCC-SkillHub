const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const html = fs.readFileSync('index.html', 'utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const elements = {};
for (const id of ['extra','task','project','files','result','output','status','filter','search','count','list','selected','scenario-summary','keep-project','reset-dialog','roots','ticker-area','result-heading','selected-count','ticker-one','ticker-two','ticker-pause','task-section','prepare-button','prepare-message']) {
  elements[id] = {value:'',textContent:'',innerHTML:'',hidden:false,checked:false,addEventListener(){},focus(){},scrollIntoView(){},setAttribute(key,value){this[key]=value},classList:{toggle(){return true}}};
}
elements.filter.value = 'all';
const copied = [];
const context = {document:{getElementById:id=>elements[id]},localStorage:{getItem:()=>null,setItem(){},removeItem(){}},navigator:{clipboard:{writeText:async value=>copied.push(value)}},fetch:async()=>({ok:true,json:async()=>({skills:[],errors:[],scan_token:'x'})})};
vm.createContext(context);
vm.runInContext(js.replace(/ load\(\);\s*$/, ''), context);
vm.runInContext("skills=[{path:'p',name:'arkui-performance-analysis',description:'性能分析',root:'root',basic_ok:true}];ticker();render()", context);
assert.strictEqual(elements.list.innerHTML, '');
assert.strictEqual(elements.count.textContent, '');
assert(elements['ticker-one'].innerHTML.includes('性能分析'));
vm.runInContext("openTask()", context);
assert(elements['prepare-message'].textContent.includes('先搜索'));
vm.runInContext("$('search').value='鸿蒙性能';render()", context);
assert(elements.list.innerHTML.includes('arkui-performance-analysis'));
assert(elements['ticker-area'].hidden);
vm.runInContext("selected=['p'];$('task').value='分析性能';generate();openTask()", context);
assert(elements.output.value.includes('arkui-performance-analysis'));
assert.strictEqual(elements['task-section'].hidden, false);
assert.strictEqual(elements['prepare-button']['aria-expanded'], 'true');
vm.runInContext("$('task').value='已修改';checkStale();copyText()", context);
assert(elements.status.textContent.includes('重新生成'));
assert.strictEqual(copied.length, 0);
vm.runInContext('closeTask()', context);
assert.strictEqual(elements['task-section'].hidden, true);
console.log('首页空状态、搜索、选择、任务展开和过期保护：通过');
const flags = [];
for (const id of ['ticker-one','ticker-two']) {
  elements[id].parentElement = {clientWidth: 800, classList:{toggle(name,value){flags.push([name,value])}}};
  elements[id].querySelector = () => ({scrollWidth: id === 'ticker-one' ? 600 : 1000});
}
vm.runInContext('updateTickerLayout()', context);
assert.deepStrictEqual(flags, [['short',true],['short',false]]);
console.log('技能流根据容器宽度避免短内容重复：通过');
