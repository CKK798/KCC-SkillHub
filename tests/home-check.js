const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const html = fs.readFileSync('index.html', 'utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const elements = {};
for (const id of ['extra','task','project','files','result','output','status','filter','search','count','list','selected','scenario-summary','keep-project','reset-dialog','roots','ticker-area','result-heading','selected-count','ticker-one','ticker-two','ticker-pause','task-section','prepare-button','prepare-message','scan-total','scan-details','environment','environment-details','target','mode','task-defaults']) {
  elements[id] = {value:'',textContent:'',innerHTML:'',hidden:false,checked:false,addEventListener(){},focus(){},scrollIntoView(){},setAttribute(key,value){this[key]=value},classList:{toggle(){return true}}};
}
elements.filter.value = 'all';
elements.target.value = 'local';
elements.mode.value = 'execute';
const copied = [];
const context = {document:{getElementById:id=>elements[id]},localStorage:{getItem:()=>null,setItem(){},removeItem(){}},navigator:{clipboard:{writeText:async value=>copied.push(value)}},fetch:async()=>({ok:true,json:async()=>({skills:[],errors:[],scan_token:'x'})})};
vm.createContext(context);
vm.runInContext(js.replace(/ load\(\);\s*$/, ''), context);
vm.runInContext("scanState='ready';skills=[{path:'p',name:'arkui-performance-analysis',description:'性能分析',root:'root',basic_ok:true}];ticker();render()", context);
assert(elements.list.innerHTML.includes('arkui-performance-analysis'));
assert.strictEqual(elements.count.textContent, '显示全部 1 个技能');
assert(elements['ticker-one'].innerHTML.includes('性能分析'));
vm.runInContext("openTask()", context);
assert(elements['prepare-message'].textContent.includes('先搜索'));
vm.runInContext("$('search').value='鸿蒙性能';render()", context);
assert(elements.list.innerHTML.includes('arkui-performance-analysis'));
assert(elements['ticker-area'].hidden);
assert.strictEqual(elements.count.textContent, '显示 1 个结果，共扫描到 1 个技能');
vm.runInContext("selected=['p'];$('task').value='分析性能';generate();openTask()", context);
assert(elements.output.value.includes('arkui-performance-analysis'));
assert(elements.output.value.includes('SKILL.md：p'));
vm.runInContext("$('target').value='chat';generate()", context);
assert(!elements.output.value.includes('SKILL.md：p'));
assert(elements.output.value.includes('无法直接访问'));
vm.runInContext("$('mode').value='analyze';generate()", context);
assert(elements.output.value.includes('不修改文件'));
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

(async () => {
  context.fetch = async () => ({ok:true,json:async()=>({skills:[{path:'p',name:'test',description:'测试',root:'root',basic_ok:true}],errors:['目录不可用'],scan_token:'token',roots:[{path:'root',count:1,status:'完成'},{path:'missing',count:0,status:'不可用'}]})});
  await vm.runInContext('load()', context);
  assert(elements['scan-total'].innerHTML.includes('1'));
  assert(elements['scan-details'].innerHTML.includes('目录不可用'));
  assert(elements['scan-details'].innerHTML.includes('missing'));
  vm.runInContext("$('search').value='test';render()", context);
  assert(elements['scan-details'].innerHTML.includes('目录不可用'));
  console.log('扫描总数、目录统计及错误持续显示：通过');
})().catch(error => { console.error(error); process.exitCode = 1; });
