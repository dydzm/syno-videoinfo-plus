const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('dist/VideoInfoPlus-Setup.html','utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const controls = {key:{value:'bad'},save:{},status:{}};
let blob,download;
const document = {documentElement:{},
 getElementById: k=>(controls[k]??={}),
 createElement: ()=>({click(){download=this.download}})
};
vm.runInNewContext(js,{navigator:{language:"en"},document,Blob,atob,TextEncoder,setTimeout:()=>{},
 URL:{createObjectURL:b=>{blob=b;return 'test'}}});
controls.switch.onclick();assert.equal(document.documentElement.lang,"ko");
controls.save.onclick();
assert.equal(blob,undefined);
controls.key.value='f'.repeat(32);
controls.save.onclick();
assert.equal(download,'VideoInfoPlus.zip');
assert.equal(controls.key.value,'');
blob.arrayBuffer().then(raw=>{
 const bytes=Buffer.from(raw);
 const text=bytes.toString();
 if(process.argv[2]) fs.writeFileSync(process.argv[2],bytes);
 assert(text.includes('KEY = "'+'f'.repeat(32)+'"'));
 assert(!text.includes('VIDEO_IP_KEY_PLACEHOLDER'));
 console.log('Offline key validation and ZIP generation OK');
});
