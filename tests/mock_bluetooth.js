// Fake Sphero Mini for end-to-end testing of the driver
(() => {
  const SOP=0x8D,EOP=0xD8,ESC=0xAB; const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)); window.__bot={x:0,y:0,h:0,cmdH:0,cmdS:0,t:0,pitch:0,roll:0,leds:[]};
  function enc(flags,did,cid,seq,err,data){const body=[flags,did,cid,seq]; if(flags&1) body.push(err); body.push(...data);
    let s=0; for(const b of body) s=(s+b)&255; body.push(~s&255); const o=[SOP]; for(const b of body){ if(b===SOP||b===EOP||b===ESC) o.push(ESC,b&0x77); else o.push(b);} o.push(EOP); return o;}
  window.__mockLog=[];
  class Char extends EventTarget { constructor(uuid,props){super();this.uuid=uuid;this.properties=props;this.buf=[];this.esc=false;this.inPkt=false;}
    async startNotifications(){return this;}
    async readValue(){ return new DataView(new Uint8Array([87]).buffer); }
    async writeValueWithResponse(v){ return this._w(v);} async writeValueWithoutResponse(v){return this._w(v);}
    _w(v){ const b=new Uint8Array(v.buffer?v.buffer.slice(v.byteOffset,v.byteOffset+v.byteLength):v);
      if(this.uuid.startsWith('00020005')){ window.__mockLog.push('antidos:'+new TextDecoder().decode(b)); return; }
      for(const x of b){ if(x===SOP){this.buf=[];this.inPkt=true;continue;} if(!this.inPkt) continue; if(x===EOP){this.inPkt=false; this._handle(this.buf); continue;} if(x===ESC){this.esc=true;continue;} this.buf.push(this.esc?x|0x88:x); this.esc=false; } }
    _notify(bytes){ // split into small chunks to exercise the parser
      this.q=(this.q||Promise.resolve()).then(async()=>{ await Promise.resolve(); for(let i=0;i<bytes.length;i+=7){ const chunk=new Uint8Array(bytes.slice(i,i+7)); this.value=new DataView(chunk.buffer); this.dispatchEvent(new Event('characteristicvaluechanged')); } }); }
    _handle(p){ const [flags,did,cid,seq,...rest]=p; const data=rest.slice(0,-1); window.__mockLog.push(`${did.toString(16)}:${cid.toString(16)} [${data.join(',')}]`);
      let resp=[], err=0; const k=did*256+cid;
      if(k===0x1000) resp=data;
      else if(k===0x1100) resp=[0,7,0,0x13,0,2];
      else if(k===0x1101) resp=[0,4,0,1,0,0];
      else if(k===0x1103) resp=[3];
      else if(k===0x1106) resp=[...new TextEncoder().encode('C9:12:AB:34:8D:D8')];
      else if(k===0x1139) resp=[0,0,0,0,0,0x2b,0x6e,0x40];
      else if(k===0x1303) resp=[0x01,0x9c]; // 4.12 V
      else if(k===0x1304) resp=[3];
      else if(k===0x1112||k===0x1138||k===0x1113||k===0x1120) err=2;
      else if(k===0x180c){ this.ext=((data[0]<<24)>>>0)+(data[1]<<16)+(data[2]<<8)+data[3]; }
      else if(k===0x1606){ this.bot.hOff = this.bot.h; this.bot.cmdH = 0; }
      else if(k===0x1607){ this.bot.raw=null; this.bot.cmdS=data[0]; this.bot.cmdH=(data[1]<<8)|data[2]; }
      else if(k===0x1601){ const sg=m=>m===1?1:m===2?-1:0; const l=sg(data[0])*data[1], r=sg(data[2])*data[3]; this.bot.raw=(l||r)?{l,r}:null; this.bot.rawLog=(this.bot.rawLog||[]).concat([[l,r]]); if(!l&&!r) this.bot.cmdS=0; }
      else if(k===0x1a0e){ this.bot.leds.push(data.join(',')); }
      else if(k===0x160c){ if(this.bot.noStab) err=2; else this.bot.stab=data[0]; }   // __bots[i].noStab = true: refuse it like some real Minis
      else if(k===0x1301){ this.bot.slept=true; setTimeout(()=>this.bot.dev.gatt.disconnect(),300); }
      else if(k===0x1800){ const interval=(data[0]<<8)|data[1]; const mask=((data[3]<<24)>>>0)+(data[4]<<16)+(data[5]<<8)+data[6]; this._stream(interval,mask); }
      this._notify(enc(0x09,did,cid,seq,err,resp)); }
    _stream(interval,mask){ clearInterval(this.timer); window.__mockMask=[mask,this.ext||0]; if(!interval) return;
      const B=this.bot; const dt=interval/1000;
      this.timer=setInterval(()=>{ B.t+=dt;
        // simple physics: heading turns toward command, speed ~0.8 cm/s per unit
        let dh=((((B.cmdH+(B.hOff||0))%360)-B.h+540)%360)-180;
        if(B.raw){ dh=(B.raw.l-B.raw.r)*1.2*dt; B.h=(B.h+dh+360)%360; } else B.h=(B.h+clamp(dh,-400*dt,400*dt)+360)%360;   // raw motors: tank-style
        const v=B.raw?(B.raw.l+B.raw.r)/2*0.6:B.cmdS*0.8; let nx=B.x+Math.sin(B.h*Math.PI/180)*v*dt, ny=B.y+Math.cos(B.h*Math.PI/180)*v*dt;
        const W_=window.__walls||[-90,130,-70,150]; const inBox=(x,y)=> x>W_[0]&&x<W_[1]&&y>W_[2]&&y<W_[3] && !(x>20&&x<60&&y>40&&y<80);
        if(!inBox(nx,ny)){ nx=B.x; ny=B.y; if(v>0 && B.t-(B.lastHit||0)>0.6){ B.lastHit=B.t; B.hits=(B.hits||0)+1; this._notify(enc(0x08,0x18,0x12,0xFF,0,new Array(16).fill(0))); } }
        // the other connected robot is a 4.5 cm ball: no driving through it; bumping it gives both a collision and knocks it back
        const O=(window.__bots||[]).find(o=>o!==B&&o.dev&&o.dev.gatt.connected);
        if(O&&B.dev&&B.dev.gatt.connected){ const d0=Math.hypot(B.x-O.x,B.y-O.y), dx=nx-B.x, dy=ny-B.y, L2=dx*dx+dy*dy;
          const tt=L2?clamp(((O.x-B.x)*dx+(O.y-B.y)*dy)/L2,0,1):0, dmin=Math.hypot(B.x+dx*tt-O.x,B.y+dy*tt-O.y);   // closest point of this step
          if(dmin<4.5&&(O.x-B.x)*dx+(O.y-B.y)*dy>0){ const tc=Math.max(0,tt-Math.sqrt(4.5*4.5-dmin*dmin)/Math.sqrt(L2||1)); nx=B.x+dx*tc; ny=B.y+dy*tc; const T=performance.now()/1000;
            if(T-(B.lastBump||0)>0.5){ B.lastBump=O.lastBump=T; B.bumps=(B.bumps||0)+1; O.bumps=(O.bumps||0)+1;
              const ux=(O.x-B.x)/(d0||1), uy=(O.y-B.y)/(d0||1); O.x+=ux*3; O.y+=uy*3;
              const pkt=sp=>{ const a=new Array(16).fill(0); a[11]=clamp(Math.round(sp),0,255); return a; };
              this._notify(enc(0x08,0x18,0x12,0xFF,0,pkt(v))); O.api._notify(enc(0x08,0x18,0x12,0xFF,0,pkt(O.cmdS*0.8))); } } }
        B.x=nx; B.y=ny;
        let yw=((B.h-(B.hOff||0))%360+360)%360; const yaw = yw>180?yw-360:yw;
        const lr=B.rotLoc?(B.hOff||0)*Math.PI/180:0, sl=(B.slip||1), LX=(B.x*Math.cos(lr)-B.y*Math.sin(lr))*sl, LY=(B.x*Math.sin(lr)+B.y*Math.cos(lr))*sl; const vx=Math.sin(B.h*Math.PI/180)*v, vy=Math.cos(B.h*Math.PI/180)*v;
        const N=[[0x2000000,0],[0x1000000,0],[0x800000,0],[0x400000,1],[0x40000,B.pitch],[0x20000,B.roll],[0x10000,yaw],[0x8000,(B.acc||[0.02,-0.01,1])[0]],[0x4000,(B.acc||[0.02,-0.01,1])[1]],[0x2000,(B.acc||[0.02,-0.01,1])[2]],[0x200,1000],[0x40,LX/100],[0x20,LY/100],[0x10,vx/100],[0x8,vy/100],[0x4,v]];
        const vals=[]; for(const [bit,val] of N) if(mask&bit) vals.push(val);
        const ext=this.ext||0; for(const [bit,val] of [[0x2000000,Math.sin(B.t)*20],[0x1000000,0],[0x800000,dh]]) if(ext&bit) vals.push(val);
        const dv=new DataView(new ArrayBuffer(vals.length*4)); vals.forEach((v,i)=>dv.setFloat32(i*4,v,false));
        this._notify(enc(0x08,0x18,0x02,0xFF,0,[...new Uint8Array(dv.buffer)]));
      }, interval); }
  }
  // One fake robot per call: the first requestDevice() gives robot A (window.__bot), the next gives robot B (window.__bots[1]).
  function makeRobot(name, id, bot) {
    const C = (uuid, props) => { const c = new Char(uuid, props); c.bot = bot; return c; };
    const api=C('00010002',{write:true,writeWithoutResponse:true,notify:true});
    const anti=C('00020005',{write:false,writeWithoutResponse:true});
    const dfu=C('00020002',{notify:true});
    const bat=C('2a19',{read:true});
    const svc={ '00010001-574f-4f20-5370-6865726f2121':{getCharacteristic:async()=>api},
      '00020001-574f-4f20-5370-6865726f2121':{getCharacteristic:async u=>u.startsWith('00020005')?anti:dfu},
      'battery_service':{getCharacteristic:async()=>bat} };
    const device=new EventTarget(); device.name=name; device.id=id; bot.dev=device; bot.api=api;
    device.gatt={connected:false, connect:async()=>{device.gatt.connected=true; return {getPrimaryService:async u=>svc[u]};}, disconnect(){device.gatt.connected=false; clearInterval(api.timer); device.dispatchEvent(new Event('gattserverdisconnected'));}};
    return { device, api };
  }
  const robots = [makeRobot('SM-TEST', 'mock123', window.__bot),
                  makeRobot('SM-TEST2', 'mock456', window.__bot2 = {x:0,y:0,h:0,cmdH:0,cmdS:0,t:0,pitch:0,roll:0,leds:[]})];
  window.__bots = [window.__bot, window.__bot2];
  window.__mockDevices = robots.map(r => r.device);
  // The chooser "picks" the first robot that isn't connected yet (or robot window.__pick, if set).
  Object.defineProperty(navigator,'bluetooth',{value:{requestDevice:async()=>{
    if (window.__pick !== undefined) { const d = robots[window.__pick].device; window.__pick = undefined; return d; }
    const free = robots.find(r => !r.device.gatt.connected); return (free || robots[0]).device; }, getAvailability:async()=>true}});
  window.__mockApi=robots[0].api; window.__mockApi2=robots[1].api;
  // a collision on robot i alone (like hitting a wall), with the robot's speed byte
  window.__collide=(i,sp=60)=>{ const a=new Array(16).fill(0); a[11]=sp; robots[i].api._notify(enc(0x08,0x18,0x12,0xFF,0,a)); };
})();
