const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),target=path.join(root,'output/conversion-release-26093001');
const deployed=path.join(root,'output/deploy-reading-journey-v5');
const readJson=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const evidence=readJson(path.join(root,'output/reading-journey-v5/release-manifest.json'));
const manifestPath=path.join(target,'release-manifest.json'),manifest=readJson(manifestPath);
const reviewed=new Set(Object.keys(manifest.files));
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const normal=data=>data.toString('utf8').replace(/\r\n/g,'\n');
for(const item of evidence.files){
 const relative=item.path.replace(/\\/g,'/'),destination=path.join(target,relative);
 let content=fs.readFileSync(path.join(deployed,relative));
 assert.equal(sha(content),item.sha256.toLowerCase(),relative);
 fs.mkdirSync(path.dirname(destination),{recursive:true});
 if(reviewed.has(relative)){
  const base=fs.readFileSync(path.join(root,'output/reading-journey-baseline',relative));
  const ours=fs.readFileSync(destination);
  assert.ok(normal(content)===normal(base)||normal(content)===normal(ours),'Review overlap: '+relative);
  content=ours;
 }
 if(!fs.existsSync(destination)||!fs.readFileSync(destination).equals(content))fs.writeFileSync(destination,content);
}
manifest.deployed_baseline={web:evidence.new_web,api:'registry.fly.io/sajudang-api:reading-journey-v5-20260930',verified_files:evidence.files.length};
for(const relative of reviewed)manifest.files[relative]=sha(fs.readFileSync(path.join(target,relative)));
fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2));
console.log('Verified',evidence.files.length,'deployed files; preserved engine 0.3.2; merged',reviewed.size,'conversion files.');
