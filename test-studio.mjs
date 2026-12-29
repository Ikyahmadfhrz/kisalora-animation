import assert from 'node:assert/strict'
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {spawnSync} from 'node:child_process'
import worker from './studio.mjs'
const project={version:'1.1',title:'Film uji',hero:{name:'Nia',kind:1,coat:0,fur:2},scenes:[{line:'Halo <langit> & awan',sub:true,name:'Pertama',duration:4,bg:0,motion:0},{line:'Sampai nanti',sub:false,name:'Kedua',duration:3,bg:2,motion:1}]}
const render=data=>worker.fetch(new Request('https://studio.test/render',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}))
const html=await (await worker.fetch(new Request('https://studio.test/'))).text()
assert.ok(html.includes('Reitzyyy Animation Studio'))
const response=await render(project)
assert.equal(response.status,200)
const svg=await response.text()
assert.ok(svg.includes('Halo &lt;langit&gt; &amp; awan'))
assert.ok(!svg.includes('Sampai nanti'))
assert.ok(svg.includes('begin="4s" dur="3s"'))
assert.ok(svg.includes('animateTransform')&&!svg.includes('NaN'))
for(const scenes of [[],Array(13).fill(project.scenes[0])])assert.equal((await render({...project,scenes})).status,400)
const root=mkdtempSync(join(tmpdir(),'studio-'))
try{
 const file=join(root,'sample.json'),dir=join(root,'episode')
 const run=()=>spawnSync(process.platform==='win32'?'python':'python3',['studio_import.py',file,dir],{cwd:new URL('.',import.meta.url),encoding:'utf8'})
 writeFileSync(file,JSON.stringify({...project,voice:'data:audio/wav;base64,@@'}))
 assert.notEqual(run().status,0)
 writeFileSync(file,JSON.stringify(project))
 const imported=run()
 assert.equal(imported.status,0,imported.stderr)
 assert.equal(readFileSync(join(dir,'script.txt'),'utf8'),'Halo <langit> & awan\nSampai nanti\n')
 assert.equal(JSON.parse(readFileSync(join(dir,'board.json'))).panel.length,2)
 assert.deepEqual(JSON.parse(readFileSync(join(dir,'flow.json'))).lulus,{})
 assert.notEqual(run().status,0)
 console.log('OK · studio, render SVG, validasi, impor, persetujuan, proteksi folder')
}finally{rmSync(root,{recursive:true,force:true})}
