const $=id=>document.getElementById(id)
const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')
const hash=async b=>hex(await crypto.subtle.digest('SHA-256',b))
function download(data,name){
 const a=$('save')
 URL.revokeObjectURL(a.href)
 a.href=URL.createObjectURL(new Blob([data]))
 a.download=name
 a.textContent='Download '+name
 a.hidden=false
}
$('go').onclick=async()=>{
 $('save').hidden=true
 $('go').disabled=true
 $('result').textContent='Working…'
 try{
 const r=await run()
 $('result').textContent=typeof r==='string'?r:JSON.stringify(r,null,2)
 }catch(e){$('result').textContent=e.message}
 finally{$('go').disabled=false}
}
$('data').value="{\"seconds\":0,\"pump_speed_rpm\":1800,\"valve_position_pct\":65,\"pressure_bar\":4.5}\n{\"seconds\":1,\"pump_speed_rpm\":1800,\"valve_position_pct\":65,\"pressure_bar\":4.5}\n{\"seconds\":2,\"pump_speed_rpm\":1800,\"valve_position_pct\":9,\"pressure_bar\":8.1}\n"
function run(){const lines=$('data').value.trimEnd().split('\n'); if(!lines[0]&&lines.length===1)throw Error('Enter records first.')

let prev
const findings=[]
lines.forEach((line,i)=>{
 let row
 try{row=JSON.parse(line)}catch{}
 const {seconds:t,pump_speed_rpm:s,valve_position_pct:v,pressure_bar:p}=row||{}
 const issues=[]
 if(![t,s,v,p].every(Number.isFinite)||t<0||(prev&&t<=prev.t)){
  issues.push('invalid_sample');prev=null
 }else{
  if(v<0||v>100||s<0||p<0)issues.push('invalid_range')
  if(p>=8)issues.push('pressure_warning')
  if(s>3000)issues.push('speed_warning')
  if(s>1200&&v<10)issues.push('INTLK-001')
  if(s>1000&&v<2)issues.push('INTLK-002')
  const valid=!issues.includes('invalid_range')
  if(prev&&valid){
   if(Math.abs(s-prev.s)>(t-prev.t)*300)issues.push('pump_ramp')
   if(Math.abs(v-prev.v)>(t-prev.t)*20)issues.push('valve_slew')
  }
  prev=valid?{t,s,v}:null
 }
 if(issues.length)findings.push({line:i+1,issues})
})
return {samples:lines.length,findings}

}