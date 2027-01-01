// Headless JavaScript/Canvas logic test; not a real browser or optical test.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const s=fs.readFileSync(path.join(__dirname,'index.html'),'utf8').split('<script>')[1].split('</script>')[0];
let pixels=0,hash=0,callback;
const ctx={fillRect(){pixels=0;hash=0},beginPath(){},stroke(){},moveTo(){},lineTo(){},arc(x,y,r){this.point=[x,y,r]},fill(){pixels++;hash=(hash*31+Math.round(this.point[0]*10)+Math.round(this.point[1]*10)*7)>>>0}};
let textHash=0,textLit=0;
const offscreen={getContext:()=>({createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData(frame){textHash=0;textLit=0;for(let i=3;i<frame.data.length;i+=4)if(frame.data[i]){textLit++;textHash=(textHash*31+i)>>>0;}}})};
ctx.drawImage=()=>{pixels+=textLit;hash=(hash*31+textHash)>>>0;};
const els={};for(const id of ['canvas','pattern','nameText','resolution','resolutionInfo','brightness','brightnessText','pause','runState','rotorAngle','gateway','device','signal','detail'])els[id]={value:'',textContent:'',className:''};
els.canvas.getContext=()=>ctx;els.pattern.value='text';els.nameText.value='REAZ ROMEN';els.resolution.value='64';els.brightness.value='45';
const sandbox={document:{getElementById:id=>els[id],createElement:()=>offscreen},requestAnimationFrame:f=>{callback=f},setInterval(){},fetch:async()=>({ok:true,json:async()=>({devices:[]})}),Math,Date,console};
vm.createContext(sandbox);vm.runInContext(s,sandbox);
callback(900);assert(textLit>10000);const highHash=textHash;
assert.equal(els.resolutionInfo.textContent,"64 virtual radial LEDs × 512 angular samples");
els.resolution.value="16";els.resolution.onchange();callback(900);assert.notEqual(textHash,highHash);assert(textLit>0);
assert.equal(els.resolutionInfo.textContent,"16 virtual radial LEDs × 256 angular samples");
els.resolution.value="64";els.resolution.onchange();callback(900);assert.equal(textHash,highHash);
const frames=[];for(const mode of ['text','orbit','spiral','wave','clock','grid','flower']){els.pattern.value=mode;callback(1000);assert(pixels>0);frames.push(hash)}
assert.equal(new Set(frames).size,7);
els.pattern.value="text";callback(1100);const runningAngle=els.rotorAngle.textContent,runningHash=hash;
callback(1200);assert.notEqual(els.rotorAngle.textContent,runningAngle);assert.notEqual(hash,runningHash);
els.pause.onclick({target:els.pause});assert.equal(els.runState.textContent,"Paused");
const stoppedAngle=els.rotorAngle.textContent;callback(1300);assert.equal(els.rotorAngle.textContent,stoppedAngle);
els.pause.onclick({target:els.pause});assert.equal(els.runState.textContent,"Running");
callback(1400);assert.notEqual(els.rotorAngle.textContent,stoppedAngle);
els.nameText.value="FINGEEN";els.nameText.oninput();callback(1000);assert(pixels>0);assert.notEqual(hash,frames[0]);els.brightness.value='70';els.brightness.oninput();assert.equal(els.brightnessText.textContent,'70%');els.pause.onclick({target:els.pause});assert.equal(els.pause.textContent,'Resume animation');
setImmediate(()=>{assert.equal(els.gateway.textContent,'Online');assert.equal(els.device.textContent,'Not connected');console.log('PASS: 7 distinct nonempty patterns, 16/64 LED text raster, editable custom name, moving rotor, pause/resume, brightness, offline device status (Node VM)')});
