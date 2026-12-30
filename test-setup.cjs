const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('dist/VideoKR-Setup.html','utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const controls = {key:{value:'bad'},save:{},status:{}};
let blob,download;
const document = {
 getElementById: k=>controls[k],
 createElement: ()=>({click(){download=this.download}})
};
vm.runInNewContext(js,{document,Blob,atob,TextEncoder,setTimeout:()=>{},
 URL:{createObjectURL:b=>{blob=b;return 'test'}}});
controls.save.onclick();
assert.equal(blob,undefined);
controls.key.value='f'.repeat(32);
controls.save.onclick();
assert.equal(download,'org.wovex.VideoKR.tar');
assert.equal(controls.key.value,'');
blob.text().then(text=>{
 assert(text.includes('KEY = "'+'f'.repeat(32)+'"'));
 assert(!text.includes('VIDEO_KR_KEY_PLACEHOLDER'));
 console.log('Offline key validation and TAR generation OK');
});
