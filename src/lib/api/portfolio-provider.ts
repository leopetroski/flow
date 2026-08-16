import { positions } from "@/lib/mock-data/portfolio";
import { PoolPosition, PortfolioProvider } from "@/types/portfolio";
export class MockPortfolioProvider implements PortfolioProvider { async getPositions():Promise<PoolPosition[]> { return positions; } }
export class ApiPortfolioProvider implements PortfolioProvider { constructor(private baseUrl:string){} async getPositions(address?:string){ const res=await fetch(`${this.baseUrl}/portfolio/${address??"demo"}`); if(!res.ok) throw new Error("Portfolio service is unavailable"); return res.json() as Promise<PoolPosition[]>; } }
