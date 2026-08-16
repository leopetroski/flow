export const usd=(value:number)=>new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",maximumFractionDigits:value<10?2:0}).format(value);
export const pct=(value:number)=>`${value.toFixed(1)}%`;
export const shortAddress=(value:string)=>value.length<10?value:`${value.slice(0,6)}…${value.slice(-4)}`;
