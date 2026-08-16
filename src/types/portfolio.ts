export type RiskLevel = "green" | "yellow" | "red";
export interface PoolPosition { id:string; protocol:string; chain:string; pair:string; token0:string; token1:string; valueUsd:number; apr:number; feesEarnedUsd:number; riskScore:number; riskLevel:RiskLevel; inRange:boolean; lowerPrice:number; currentPrice:number; upperPrice:number; }
export interface PortfolioProvider { getPositions(address?:string): Promise<PoolPosition[]>; }
export interface AppNotification { id:string; type:"info"|"warning"|"critical"|"success"; message:string; time:string; read:boolean; }
