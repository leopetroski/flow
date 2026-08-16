import { AppNotification, PoolPosition } from "@/types/portfolio";
export const positions: PoolPosition[] = [
 {id:"eth-usdc-005",protocol:"Uniswap V3",chain:"Base",pair:"ETH / USDC",token0:"ETH",token1:"USDC",valueUsd:1840,apr:14.8,feesEarnedUsd:48.42,riskScore:22,riskLevel:"green",inRange:true,lowerPrice:2800,currentPrice:3450,upperPrice:4200},
 {id:"usdc-eurc",protocol:"Aerodrome",chain:"Base",pair:"USDC / EURC",token0:"USDC",token1:"EURC",valueUsd:1210,apr:8.4,feesEarnedUsd:31.8,riskScore:18,riskLevel:"green",inRange:true,lowerPrice:.985,currentPrice:.999,upperPrice:1.015},
 {id:"weth-usdc-001",protocol:"Uniswap V3",chain:"Base",pair:"WETH / USDC",token0:"WETH",token1:"USDC",valueUsd:980,apr:12.2,feesEarnedUsd:22.15,riskScore:28,riskLevel:"green",inRange:true,lowerPrice:3000,currentPrice:3450,upperPrice:3900},
 {id:"dai-usdc",protocol:"Aerodrome",chain:"Base",pair:"DAI / USDC",token0:"DAI",token1:"USDC",valueUsd:820,apr:7.9,feesEarnedUsd:18.05,riskScore:25,riskLevel:"green",inRange:true,lowerPrice:.98,currentPrice:1.001,upperPrice:1.02},
 {id:"cbbtc-weth",protocol:"Uniswap V3",chain:"Base",pair:"cbBTC / WETH",token0:"cbBTC",token1:"WETH",valueUsd:1320,apr:24.6,feesEarnedUsd:37.6,riskScore:54,riskLevel:"yellow",inRange:true,lowerPrice:18.2,currentPrice:19.7,upperPrice:21.4},
 {id:"aero-usdc",protocol:"Aerodrome",chain:"Base",pair:"AERO / USDC",token0:"AERO",token1:"USDC",valueUsd:780,apr:38.2,feesEarnedUsd:19.5,riskScore:67,riskLevel:"yellow",inRange:false,lowerPrice:.62,currentPrice:.58,upperPrice:.94},
 {id:"degen-weth",protocol:"Uniswap V3",chain:"Base",pair:"DEGEN / WETH",token0:"DEGEN",token1:"WETH",valueUsd:680,apr:63.5,feesEarnedUsd:8.9,riskScore:86,riskLevel:"red",inRange:false,lowerPrice:.0000018,currentPrice:.0000014,upperPrice:.0000032}
];
export const notifications: AppNotification[] = [
 {id:"1",type:"critical",message:"AERO/USDC left its liquidity range.",time:"12 min ago",read:false},
 {id:"2",type:"warning",message:"USDC/EURC risk score changed from 18 to 27.",time:"1 hr ago",read:false},
 {id:"3",type:"success",message:"$18.42 in fees are available.",time:"3 hrs ago",read:false},
 {id:"4",type:"info",message:"$820 has remained idle for 14 days.",time:"Yesterday",read:true}
];
